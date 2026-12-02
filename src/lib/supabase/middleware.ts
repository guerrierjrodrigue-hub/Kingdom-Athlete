import { NextResponse, type NextRequest } from "next/server";
import { createServerClient } from "@supabase/ssr";
import type { Database } from "@/types/database";
import { SUPABASE_URL, SUPABASE_ANON_KEY, isSupabaseConfigured } from "./config";
import { safeRedirectPath } from "@/lib/utils";

/** Protected route prefixes that require an authenticated session. */
export const PROTECTED = [
  "/dashboard",
  "/fitness",
  "/nutrition",
  "/spiritual",
  "/community",
  "/challenges",
  "/course",
  "/profile",
  "/habits",
  "/journal",
  "/focus",
  "/feedback",
  "/onboarding",
  "/admin",
];

/**
 * Entry pages that an already-signed-in user should never sit on — the landing
 * page and the login / signup screens. Reopening the site (a valid session
 * cookie still in the browser) lands here and looks "logged out", so we send
 * them straight into the app instead.
 */
const AUTH_ENTRY = new Set(["/", "/login", "/signup"]);

/**
 * Where to send a signed-in user who hits an auth-entry page. `/login` honours
 * its existing `?redirect=` (the guard sets it when bouncing an anonymous user
 * off a protected page); everything else goes to the app home. The destination
 * is never itself an auth-entry page, which would loop.
 */
function authedDestination(request: NextRequest, path: string): string {
  let dest = "/dashboard";
  if (path === "/login") {
    dest = safeRedirectPath(request.nextUrl.searchParams.get("redirect"));
  }
  if (AUTH_ENTRY.has(dest.split("?")[0])) dest = "/dashboard";
  return dest;
}

/** A well-formed `https://…` Supabase URL is required; anything else is ignored. */
function hasValidConfig(): boolean {
  if (!isSupabaseConfigured()) return false;
  try {
    const u = new URL(SUPABASE_URL);
    return u.protocol === "https:";
  } catch {
    return false;
  }
}

function redirectToLogin(request: NextRequest, path: string) {
  const url = request.nextUrl.clone();
  url.pathname = "/login";
  url.searchParams.set("redirect", path);
  return NextResponse.redirect(url);
}

/**
 * Whether this is a speculative `next/link` prefetch, not a navigation the user
 * actually made. Next.js sends `Next-Router-Prefetch` for App Router prefetches;
 * browsers also advertise prefetch via `Sec-Purpose`/`purpose: prefetch`.
 *
 * We must NOT refresh the Supabase session on these. Refresh tokens are
 * single-use and rotate, so calling `auth.getUser()` here rotates the token
 * server-side — but the browser does not reliably commit `Set-Cookie` from a
 * background/prefetch response (notably iOS standalone PWAs). The browser is
 * then stranded on the pre-rotation token, which dies after Supabase's refresh
 * reuse window (~10s), and the next real navigation is bounced to /login. A
 * dynamic protected page is not rendered during prefetch anyway, so skipping
 * the refresh here costs nothing and the real navigation still rotates and
 * persists the cookie normally.
 */
function isPrefetch(request: NextRequest): boolean {
  const h = request.headers;
  return (
    h.get("next-router-prefetch") === "1" ||
    h.get("purpose") === "prefetch" ||
    (h.get("sec-purpose") ?? "").includes("prefetch")
  );
}

/**
 * Refresh the Supabase session cookie on each request and guard protected
 * routes.
 *
 * SECURITY — two failure modes are handled differently on purpose:
 *
 * 1. Supabase NOT configured (hasValidConfig() === false): fail OPEN. This is
 *    the intentional zero-config demo mode running on mock data; there is no
 *    real user data to protect.
 *
 * 2. Supabase configured but auth.getUser() throws (network failure, Supabase
 *    down, …): fail CLOSED on PROTECTED routes (redirect to /login). Public
 *    routes still pass through so the marketing site stays up during an outage.
 *
 * Do not merge these into a single "let it through" catch: an outage would
 * otherwise expose every protected page to anonymous visitors.
 * Covered by src/lib/supabase/middleware.test.ts.
 */
export async function updateSession(request: NextRequest) {
  if (!hasValidConfig()) return NextResponse.next();

  // Speculative prefetches must not rotate the single-use refresh token (see
  // isPrefetch). Pass them straight through: the real navigation refreshes and
  // guards. Guarding here would also force a login redirect onto a request the
  // user never made.
  if (isPrefetch(request)) return NextResponse.next({ request });

  const path = request.nextUrl.pathname;
  const needsAuth = PROTECTED.some(
    (p) => path === p || path.startsWith(p + "/"),
  );

  let response = NextResponse.next({ request });

  try {
    const supabase = createServerClient<Database>(
      SUPABASE_URL,
      SUPABASE_ANON_KEY,
      {
        cookies: {
          getAll() {
            return request.cookies.getAll();
          },
          setAll(cookiesToSet) {
            cookiesToSet.forEach(({ name, value }) =>
              request.cookies.set(name, value),
            );
            response = NextResponse.next({ request });
            cookiesToSet.forEach(({ name, value, options }) =>
              response.cookies.set(name, value, options),
            );
          },
        },
      },
    );

    const {
      data: { user },
    } = await supabase.auth.getUser();

    if (needsAuth && !user) return redirectToLogin(request, path);

    // Already signed in and sitting on the landing / login / signup page:
    // send them into the app so a returning user never looks logged out.
    // Carry over any cookies the refresh above wrote, so the rotated session
    // is not dropped on the redirect.
    if (user && AUTH_ENTRY.has(path)) {
      const dest = new URL(authedDestination(request, path), request.nextUrl.origin);
      const redirectRes = NextResponse.redirect(dest);
      response.cookies.getAll().forEach((c) => redirectRes.cookies.set(c));
      return redirectRes;
    }

    return response;
  } catch {
    // Supabase IS configured but unreachable. Fail closed on protected routes
    // (see the SECURITY note above); public routes continue normally.
    if (needsAuth) return redirectToLogin(request, path);
    return response;
  }
}
