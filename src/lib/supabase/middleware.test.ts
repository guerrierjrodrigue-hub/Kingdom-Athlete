import { describe, it, expect, vi, beforeEach } from "vitest";
import { NextRequest } from "next/server";

type CookieToSet = { name: string; value: string; options?: Record<string, unknown> };

const state = vi.hoisted(() => ({
  configured: true,
  getUser: (async () => ({ data: { user: null } })) as () => Promise<unknown>,
  // When non-empty, a getUser() call first writes these through the cookie
  // adapter — simulating @supabase/ssr rotating the session on refresh.
  cookiesOnRefresh: [] as CookieToSet[],
  getUserCalls: 0,
}));

vi.mock("./config", () => ({
  SUPABASE_URL: "https://example.supabase.co",
  SUPABASE_ANON_KEY: "anon-key",
  isSupabaseConfigured: () => state.configured,
}));

// Mock that honours the cookie adapter: getUser() replays `cookiesOnRefresh`
// through setAll, exactly as the real client does when it rotates the token.
vi.mock("@supabase/ssr", () => ({
  createServerClient: (
    _url: string,
    _key: string,
    opts: { cookies: { setAll(c: CookieToSet[]): void } },
  ) => ({
    auth: {
      getUser: () => {
        state.getUserCalls += 1;
        if (state.cookiesOnRefresh.length > 0) {
          opts.cookies.setAll(state.cookiesOnRefresh);
        }
        return state.getUser();
      },
    },
  }),
}));

import { updateSession } from "./middleware";

const req = (path: string, headers?: Record<string, string>) =>
  new NextRequest(`https://app.test${path}`, headers ? { headers } : undefined);
const isLoginRedirect = (res: Response) =>
  res.status === 307 &&
  new URL(res.headers.get("location")!).pathname === "/login";

describe("updateSession", () => {
  beforeEach(() => {
    state.configured = true;
    state.getUser = async () => ({ data: { user: null } });
    state.cookiesOnRefresh = [];
    state.getUserCalls = 0;
  });

  it("fails open when Supabase is not configured (demo mode)", async () => {
    state.configured = false;
    const res = await updateSession(req("/dashboard"));
    expect(isLoginRedirect(res)).toBe(false);
  });

  // Regression guard: an auth outage must never expose protected pages.
  it("redirects protected routes to /login when getUser() throws", async () => {
    state.getUser = async () => {
      throw new Error("network down");
    };
    const res = await updateSession(req("/dashboard/today"));
    expect(isLoginRedirect(res)).toBe(true);
    expect(new URL(res.headers.get("location")!).searchParams.get("redirect"))
      .toBe("/dashboard/today");
  });

  it("lets public routes through when getUser() throws", async () => {
    state.getUser = async () => {
      throw new Error("network down");
    };
    const res = await updateSession(req("/pricing"));
    expect(isLoginRedirect(res)).toBe(false);
  });

  it("redirects anonymous users on protected routes", async () => {
    const res = await updateSession(req("/profile"));
    expect(isLoginRedirect(res)).toBe(true);
  });

  it("lets authenticated users through", async () => {
    state.getUser = async () => ({ data: { user: { id: "u1" } } });
    const res = await updateSession(req("/profile"));
    expect(isLoginRedirect(res)).toBe(false);
  });

  // The crux of the "random logout" bug: when the session is refreshed, the
  // rotated auth cookies MUST be written back onto the response, or the browser
  // keeps a stale (soon-dead) refresh token and gets bounced to /login later.
  it("writes rotated auth cookies onto the response when the session refreshes", async () => {
    state.getUser = async () => ({ data: { user: { id: "u1" } } });
    state.cookiesOnRefresh = [
      { name: "sb-access-token", value: "new-access", options: { path: "/" } },
      { name: "sb-refresh-token", value: "new-refresh", options: { path: "/" } },
    ];

    const res = await updateSession(req("/dashboard"));

    expect(isLoginRedirect(res)).toBe(false);
    expect(res.cookies.get("sb-access-token")?.value).toBe("new-access");
    expect(res.cookies.get("sb-refresh-token")?.value).toBe("new-refresh");
    // And the browser actually receives them.
    const setCookie = res.headers.get("set-cookie") ?? "";
    expect(setCookie).toContain("sb-refresh-token=new-refresh");
  });

  // Speculative prefetches must not rotate the single-use refresh token, and
  // must not force a login redirect onto a request the user never made.
  const prefetchHeaders: Record<string, string>[] = [
    { "next-router-prefetch": "1" },
    { "sec-purpose": "prefetch" },
    { purpose: "prefetch" },
  ];
  for (const header of prefetchHeaders) {
    it(`skips refresh + guard for prefetch requests (${JSON.stringify(header)})`, async () => {
      // Even though the user is anonymous on a protected route, a prefetch is
      // passed straight through — and getUser() (which rotates the token) is
      // never called.
      const res = await updateSession(req("/dashboard", header));
      expect(isLoginRedirect(res)).toBe(false);
      expect(state.getUserCalls).toBe(0);
    });
  }

  it("still refreshes + guards a real (non-prefetch) navigation", async () => {
    const res = await updateSession(req("/dashboard"));
    expect(state.getUserCalls).toBe(1);
    expect(isLoginRedirect(res)).toBe(true); // anonymous -> guarded
  });

  // A returning user with a valid session must land in the app, not on the
  // landing / login / signup pages (which look "logged out").
  const redirectsTo = (res: Response) =>
    res.status === 307 ? new URL(res.headers.get("location")!).pathname : null;

  describe("signed-in user on an auth-entry page", () => {
    beforeEach(() => {
      state.getUser = async () => ({ data: { user: { id: "u1" } } });
    });

    it.each(["/", "/login", "/signup"])(
      "redirects %s to /dashboard",
      async (path) => {
        const res = await updateSession(req(path));
        expect(redirectsTo(res)).toBe("/dashboard");
      },
    );

    it("honours ?redirect= on /login", async () => {
      const res = await updateSession(req("/login?redirect=%2Fnutrition"));
      expect(redirectsTo(res)).toBe("/nutrition");
    });

    it("ignores an unsafe ?redirect= and falls back to /dashboard", async () => {
      const res = await updateSession(req("/login?redirect=https%3A%2F%2Fevil.test"));
      expect(redirectsTo(res)).toBe("/dashboard");
    });

    it("never loops back to an auth-entry page via ?redirect=", async () => {
      const res = await updateSession(req("/login?redirect=%2Fsignup"));
      expect(redirectsTo(res)).toBe("/dashboard");
    });

    it("carries refreshed cookies onto the redirect", async () => {
      state.cookiesOnRefresh = [
        { name: "sb-refresh-token", value: "rotated", options: { path: "/" } },
      ];
      const res = await updateSession(req("/"));
      expect(redirectsTo(res)).toBe("/dashboard");
      expect(res.cookies.get("sb-refresh-token")?.value).toBe("rotated");
    });

    it("leaves other public pages alone", async () => {
      for (const path of ["/pricing", "/privacy", "/terms", "/help", "/blog"]) {
        const res = await updateSession(req(path));
        expect(redirectsTo(res)).toBeNull();
      }
    });
  });

  it("does not redirect an anonymous visitor away from the landing page", async () => {
    const res = await updateSession(req("/"));
    expect(redirectsTo(res)).toBeNull();
  });
});
