import { describe, it, expect, vi, beforeEach } from "vitest";
import type { AuthedContext } from "@/lib/supabase/auth";

const state = vi.hoisted(() => ({
  ctx: null as AuthedContext | null,
}));

vi.mock("@/lib/supabase/auth", () => ({
  getAuthedContext: async () => state.ctx,
}));

vi.mock("@sentry/nextjs", () => ({
  captureException: vi.fn(),
  flush: vi.fn(async () => true),
}));

import { GET } from "./route";
import * as Sentry from "@sentry/nextjs";

/** A ctx whose profiles.is_admin lookup resolves to the given value. */
function ctxWith(isAdmin: boolean): AuthedContext {
  return {
    userId: "u1",
    supabase: {
      from: () => ({
        select: () => ({
          eq: () => ({
            single: async () => ({ data: { is_admin: isAdmin } }),
          }),
        }),
      }),
    },
  } as unknown as AuthedContext;
}

describe("GET /api/admin/sentry-test", () => {
  beforeEach(() => {
    state.ctx = null;
    vi.clearAllMocks();
  });

  it("returns 404 for an anonymous / unconfigured caller (no capture)", async () => {
    state.ctx = null;
    const res = await GET();
    expect(res.status).toBe(404);
    expect(Sentry.captureException).not.toHaveBeenCalled();
  });

  it("returns 404 for a signed-in non-admin (no capture)", async () => {
    state.ctx = ctxWith(false);
    const res = await GET();
    expect(res.status).toBe(404);
    expect(Sentry.captureException).not.toHaveBeenCalled();
  });

  it("throws a Sentry-captured error for an admin", async () => {
    state.ctx = ctxWith(true);
    await expect(GET()).rejects.toThrow(/Sentry test error/);
    expect(Sentry.captureException).toHaveBeenCalledOnce();
    expect(Sentry.flush).toHaveBeenCalled();
  });
});
