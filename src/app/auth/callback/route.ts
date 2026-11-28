import { NextResponse, after } from "next/server";
import type { User } from "@supabase/supabase-js";
import { createSupabaseServerClient } from "@/lib/supabase/server";
import { isSupabaseConfigured } from "@/lib/supabase/config";
import { createSupabaseAdminClient, isAdminClientConfigured } from "@/lib/supabase/admin";
import { maybeSendGoogleWelcome } from "@/lib/email/welcome-google";
import { safeRedirectPath } from "@/lib/utils";

/** First name from a Google profile's metadata, if any. */
function firstNameFromUser(user: User): string | null {
  const meta = (user.user_metadata ?? {}) as Record<string, unknown>;
  const given = typeof meta.given_name === "string" ? meta.given_name.trim() : "";
  if (given) return given;
  const full =
    (typeof meta.full_name === "string" && meta.full_name) ||
    (typeof meta.name === "string" && meta.name) ||
    "";
  const first = full.trim().split(/\s+/)[0] ?? "";
  return first || null;
}

/** OAuth / email-confirmation callback: exchange the code for a session. */
export async function GET(request: Request) {
  const { searchParams, origin } = new URL(request.url);
  const code = searchParams.get("code");
  const next = safeRedirectPath(searchParams.get("redirect"));

  if (code && isSupabaseConfigured()) {
    const supabase = await createSupabaseServerClient();
    const { data, error } = await supabase.auth.exchangeCodeForSession(code);
    if (!error) {
      // One-time welcome email for Google accounts. Runs AFTER the response is
      // sent, so it never blocks or delays the sign-in, and it is fully
      // self-contained (never throws). Email + password accounts are excluded
      // (they already get Supabase's confirmation email).
      const user = data.user;
      if (user && user.app_metadata?.provider === "google" && user.email && isAdminClientConfigured()) {
        const email = user.email;
        const firstName = firstNameFromUser(user);
        after(async () => {
          await maybeSendGoogleWelcome({
            admin: createSupabaseAdminClient(),
            userId: user.id,
            email,
            firstName,
          });
        });
      }
      return NextResponse.redirect(`${origin}${next}`);
    }
  }

  return NextResponse.redirect(`${origin}/login?error=auth`);
}
