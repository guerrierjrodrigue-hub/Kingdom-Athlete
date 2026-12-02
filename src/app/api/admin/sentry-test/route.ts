import { NextResponse } from "next/server";
import * as Sentry from "@sentry/nextjs";
import { getAuthedContext } from "@/lib/supabase/auth";

// Evaluated per request — never statically generated or cached.
export const dynamic = "force-dynamic";

/**
 * Whether the caller is a real, signed-in admin (profiles.is_admin). Returns
 * false for anonymous users and in demo mode (getAuthedContext is null when
 * Supabase is unconfigured or there is no session) — deliberately stricter than
 * requireAdmin, which lets demo mode through for the explorable dashboard.
 */
async function callerIsAdmin(): Promise<boolean> {
  const ctx = await getAuthedContext();
  if (!ctx) return false;
  const { data } = await ctx.supabase
    .from("profiles")
    .select("is_admin")
    .eq("id", ctx.userId)
    .single();
  return Boolean((data as { is_admin?: boolean } | null)?.is_admin);
}

/**
 * Admin-only diagnostic that deliberately throws, so we can confirm production
 * errors actually reach Sentry (see docs/RUNBOOK.md › "Testing the Sentry
 * alert"). To anyone who is not a signed-in admin it is indistinguishable from
 * a route that does not exist (404); it is never a normal user-facing endpoint.
 */
export async function GET(): Promise<Response> {
  if (!(await callerIsAdmin())) {
    return new NextResponse("Not Found", { status: 404 });
  }

  const error = new Error(
    "Sentry test error — deliberate, triggered by an admin to verify error reporting.",
  );
  // Capture explicitly (deterministic, flushed) AND throw, so the whole
  // production error path — including instrumentation.ts onRequestError — is
  // exercised end to end.
  Sentry.captureException(error, { tags: { source: "admin-sentry-test" } });
  await Sentry.flush(2000);
  throw error;
}
