import { describe, it, expect, vi, beforeEach } from "vitest";

// Sentry must be mocked before importing the module under test.
const captureException = vi.fn();
vi.mock("@sentry/nextjs", () => ({ captureException: (e: unknown) => captureException(e) }));

const {
  renderWelcomeGoogleEmail,
  sendWelcomeGoogleEmail,
  maybeSendGoogleWelcome,
} = await import("./welcome-google");

const EM_DASH = "—";
const hasEmoji = (s: string) => /\p{Extended_Pictographic}/u.test(s);

/** Chainable Supabase mock: reserve ends in .select(); reset is awaited after .eq(). */
function makeAdmin(reserveResult: { data: unknown[] | null; error: unknown }) {
  const updates: Array<Record<string, unknown>> = [];
  const chain: Record<string, unknown> = {
    eq: () => chain,
    is: () => chain,
    select: () => Promise.resolve(reserveResult),
    then: (res: (v: unknown) => unknown, rej?: (e: unknown) => unknown) =>
      Promise.resolve({ data: null, error: null }).then(res, rej),
  };
  const admin = {
    updates,
    from: () => ({
      update: (vals: Record<string, unknown>) => {
        updates.push(vals);
        return chain;
      },
    }),
  };
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  return admin as any;
}

beforeEach(() => captureException.mockClear());

describe("renderWelcomeGoogleEmail", () => {
  it("greets by first name when present", () => {
    const { subject, html, text } = renderWelcomeGoogleEmail("Jean");
    expect(subject).toBe("Bienvenue sur Kingdom Athlete");
    expect(html).toContain("Bienvenue, Jean.");
    expect(text).toContain("Bienvenue, Jean.");
  });

  it("falls back to a plain greeting without a name", () => {
    for (const v of [undefined, null, "", "   "]) {
      const { html, text } = renderWelcomeGoogleEmail(v as string | null | undefined);
      expect(html).toContain("Bienvenue.");
      expect(html).not.toContain("Bienvenue, ");
      expect(text).toContain("Bienvenue.");
    }
  });

  it("escapes HTML in the name", () => {
    const { html } = renderWelcomeGoogleEmail('<b>x</b>&"');
    expect(html).not.toContain("<b>x</b>");
    expect(html).toContain("&lt;b&gt;x&lt;/b&gt;&amp;&quot;");
  });

  it("links the button to /onboarding", () => {
    const { html, text } = renderWelcomeGoogleEmail("A");
    expect(html).toMatch(/href="https?:\/\/[^"]+\/onboarding"/);
    expect(html).toContain(">Commencer<");
    expect(text).toContain("/onboarding");
  });

  it("uses the confirmation-email design tokens", () => {
    const { html } = renderWelcomeGoogleEmail("A");
    expect(html).toContain("#0a0a0a"); // page background
    expect(html).toContain("#141414"); // card
    expect(html).toContain("#d4af37"); // gold accent
    expect(html).toContain("KINGDOM ATHLETE");
  });

  it("contains no em-dash and no emoji (with and without a name)", () => {
    for (const v of ["Zoé", undefined]) {
      const { subject, html, text } = renderWelcomeGoogleEmail(v as string | undefined);
      for (const part of [subject, html, text]) {
        expect(part.includes(EM_DASH)).toBe(false);
        expect(hasEmoji(part)).toBe(false);
      }
    }
  });

  it("includes a plain-text version with the beta note and support email", () => {
    const { text } = renderWelcomeGoogleEmail("A");
    expect(text).toContain("version bêta");
    expect(text).toContain("@");
  });
});

describe("sendWelcomeGoogleEmail", () => {
  it("hands the message to the transport and returns true", async () => {
    const sendMail = vi.fn().mockResolvedValue({ messageId: "x" });
    const ok = await sendWelcomeGoogleEmail("u@example.com", "Jean", {
      transport: { sendMail } as never,
    });
    expect(ok).toBe(true);
    expect(sendMail).toHaveBeenCalledTimes(1);
    const arg = sendMail.mock.calls[0][0];
    expect(arg.to).toBe("u@example.com");
    expect(arg.subject).toBe("Bienvenue sur Kingdom Athlete");
    expect(arg.html).toContain("Bienvenue, Jean.");
    expect(arg.text).toContain("Bienvenue, Jean.");
  });

  it("is a no-op returning false when the transport is null (unconfigured)", async () => {
    const ok = await sendWelcomeGoogleEmail("u@example.com", "Jean", { transport: null });
    expect(ok).toBe(false);
  });
});

describe("maybeSendGoogleWelcome", () => {
  it("reserves then sends exactly once when the row is free", async () => {
    const admin = makeAdmin({ data: [{ id: "u1" }], error: null });
    const send = vi.fn().mockResolvedValue(true);
    await maybeSendGoogleWelcome({
      admin,
      userId: "u1",
      email: "u@example.com",
      firstName: "Jean",
      configured: () => true,
      send,
    });
    expect(send).toHaveBeenCalledTimes(1);
    // One UPDATE (the reservation, to a timestamp), no reset.
    expect(admin.updates).toHaveLength(1);
    expect(admin.updates[0].welcome_email_sent_at).toBeTypeOf("string");
    expect(captureException).not.toHaveBeenCalled();
  });

  it("does not send when the reservation returns no row (already sent / race)", async () => {
    const admin = makeAdmin({ data: [], error: null });
    const send = vi.fn().mockResolvedValue(true);
    await maybeSendGoogleWelcome({
      admin,
      userId: "u1",
      email: "u@example.com",
      firstName: "Jean",
      configured: () => true,
      send,
    });
    expect(send).not.toHaveBeenCalled();
  });

  it("resets the column to null and reports to Sentry when sending fails", async () => {
    const admin = makeAdmin({ data: [{ id: "u1" }], error: null });
    const send = vi.fn().mockRejectedValue(new Error("smtp down"));
    await maybeSendGoogleWelcome({
      admin,
      userId: "u1",
      email: "u@example.com",
      firstName: "Jean",
      configured: () => true,
      send,
    });
    // Reservation UPDATE, then reset UPDATE back to null.
    expect(admin.updates).toHaveLength(2);
    expect(admin.updates[1].welcome_email_sent_at).toBeNull();
    expect(captureException).toHaveBeenCalledTimes(1);
  });

  it("does nothing (no reserve, no send, no throw) when SMTP is unconfigured", async () => {
    const admin = makeAdmin({ data: [{ id: "u1" }], error: null });
    const send = vi.fn();
    await maybeSendGoogleWelcome({
      admin,
      userId: "u1",
      email: "u@example.com",
      firstName: "Jean",
      configured: () => false,
      send,
    });
    expect(send).not.toHaveBeenCalled();
    expect(admin.updates).toHaveLength(0);
    expect(captureException).not.toHaveBeenCalled();
  });

  it("never throws even if the database client throws", async () => {
    const admin = {
      from: () => ({
        update: () => {
          throw new Error("db exploded");
        },
      }),
    };
    await expect(
      maybeSendGoogleWelcome({
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        admin: admin as any,
        userId: "u1",
        email: "u@example.com",
        firstName: "Jean",
        configured: () => true,
        send: vi.fn().mockResolvedValue(true),
      }),
    ).resolves.toBeUndefined();
    expect(captureException).toHaveBeenCalled();
  });
});
