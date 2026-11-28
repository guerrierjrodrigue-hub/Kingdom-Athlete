import * as Sentry from "@sentry/nextjs";
import type { Transporter } from "nodemailer";
import type { SupabaseClient } from "@supabase/supabase-js";
import { APP_URL, APP_SUPPORT_EMAIL } from "@/lib/constants";
import { createSmtpTransport, mailFrom, isSmtpConfigured } from "./smtp";

/** Escape user-controlled text before interpolating into HTML. */
function escapeHtml(s: string): string {
  return s.replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!,
  );
}

export interface RenderedEmail {
  subject: string;
  html: string;
  text: string;
}

/**
 * Welcome email for a brand-new Google account. French, tutoiement, no em-dash,
 * no emoji. Same visual language as the Supabase confirmation email: #0a0a0a
 * background, #141414 card, black header with a gold (#d4af37) bottom border,
 * gold "KINGDOM ATHLETE" wordmark, gold button with black text, table layout
 * with inline styles (Gmail / Outlook / dark-mode friendly). No tracking pixel.
 */
export function renderWelcomeGoogleEmail(firstName?: string | null): RenderedEmail {
  const name = (firstName ?? "").trim();
  const title = name ? `Bienvenue, ${escapeHtml(name)}.` : "Bienvenue.";
  const titleText = name ? `Bienvenue, ${name}.` : "Bienvenue.";
  const start = `${APP_URL}/onboarding`;

  const subject = "Bienvenue sur Kingdom Athlete";

  const html = `<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="supported-color-schemes" content="dark">
<title>${subject}</title>
</head>
<body style="margin:0; padding:0; background-color:#0a0a0a;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#0a0a0a;">
<tr>
<td align="center" style="padding:24px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:560px; width:100%; background-color:#141414; border-radius:12px; overflow:hidden;">
<tr>
<td align="center" style="background-color:#000000; border-bottom:2px solid #d4af37; padding:28px 24px;">
<span style="font-family:Georgia,'Times New Roman',serif; font-size:22px; letter-spacing:3px; color:#d4af37; font-weight:bold;">KINGDOM ATHLETE</span>
</td>
</tr>
<tr>
<td style="padding:32px 28px 8px 28px; font-family:Georgia,'Times New Roman',serif;">
<h1 style="margin:0 0 16px 0; font-size:24px; line-height:1.3; color:#f7f2ea; font-weight:bold;">${title}</h1>
<p style="margin:0 0 20px 0; font-size:16px; line-height:1.6; color:#d8d2c8;">Ton compte est prêt. Choisis ton activité (course, musculation ou les deux), puis commence ton premier plan.</p>
</td>
</tr>
<tr>
<td align="center" style="padding:8px 28px 28px 28px;">
<table role="presentation" cellpadding="0" cellspacing="0" border="0">
<tr>
<td align="center" bgcolor="#d4af37" style="border-radius:8px;">
<a href="${start}" style="display:inline-block; padding:14px 32px; font-family:Georgia,'Times New Roman',serif; font-size:16px; font-weight:bold; color:#000000; text-decoration:none; border-radius:8px;">Commencer</a>
</td>
</tr>
</table>
</td>
</tr>
<tr>
<td style="padding:0 28px 28px 28px; font-family:Georgia,'Times New Roman',serif;">
<p style="margin:0; font-size:14px; line-height:1.6; color:#9b958b;">C'est une version bêta. Si quelque chose ne va pas, utilise le bouton Commentaires dans l'app.</p>
</td>
</tr>
<tr>
<td style="padding:20px 28px; border-top:1px solid #2a2a2a; font-family:Georgia,'Times New Roman',serif;">
<p style="margin:0 0 4px 0; font-size:12px; line-height:1.5; color:#777068;">Besoin d'aide ? Écris-nous à <a href="mailto:${APP_SUPPORT_EMAIL}" style="color:#d4af37; text-decoration:none;">${APP_SUPPORT_EMAIL}</a>.</p>
<p style="margin:0; font-size:12px; line-height:1.5; color:#777068;">Kingdom Athlete, version bêta.</p>
</td>
</tr>
</table>
</td>
</tr>
</table>
</body>
</html>`;

  const text = [
    titleText,
    "",
    "Ton compte est prêt. Choisis ton activité (course, musculation ou les deux), puis commence ton premier plan.",
    "",
    `Commencer : ${start}`,
    "",
    "C'est une version bêta. Si quelque chose ne va pas, utilise le bouton Commentaires dans l'app.",
    "",
    `Besoin d'aide ? Écris-nous à ${APP_SUPPORT_EMAIL}.`,
    "Kingdom Athlete, version bêta.",
  ].join("\n");

  return { subject, html, text };
}

/**
 * Send the Google welcome email. Returns true when handed to the transport,
 * false when SMTP is unconfigured (no-op). Throws only on a transport error,
 * which the caller handles.
 */
export async function sendWelcomeGoogleEmail(
  to: string,
  firstName?: string | null,
  opts: { transport?: Transporter | null } = {},
): Promise<boolean> {
  const transport = opts.transport !== undefined ? opts.transport : createSmtpTransport();
  if (!transport) return false;
  const { subject, html, text } = renderWelcomeGoogleEmail(firstName);
  const from = mailFrom() ?? "Kingdom Athlete";
  await transport.sendMail({ from, to, subject, html, text });
  return true;
}

let warnedMissing = false;

export interface MaybeSendWelcomeOptions {
  admin: SupabaseClient;
  userId: string;
  email: string;
  firstName?: string | null;
  /** Test seam: the send function (default is the real SMTP send). */
  send?: (to: string, firstName?: string | null) => Promise<boolean>;
  /** Test seam: whether SMTP is configured (default reads env). */
  configured?: () => boolean;
}

/**
 * Reserve-then-send the one-time Google welcome email. Never throws.
 *
 *  - If SMTP is unconfigured: warn once, do nothing (no reserve, no send).
 *  - Reserve atomically: UPDATE ... SET welcome_email_sent_at = now()
 *    WHERE id = ? AND welcome_email_sent_at IS NULL RETURNING id. Only proceed
 *    if a row came back (prevents duplicate sends / races).
 *  - On send failure: reset welcome_email_sent_at back to NULL so a future
 *    login retries, and report the error to Sentry.
 */
export async function maybeSendGoogleWelcome(opts: MaybeSendWelcomeOptions): Promise<void> {
  const { admin, userId, email, firstName } = opts;
  const configured = opts.configured ?? isSmtpConfigured;
  const send = opts.send ?? ((to, fn) => sendWelcomeGoogleEmail(to, fn));

  try {
    if (!configured()) {
      if (!warnedMissing) {
        warnedMissing = true;
        console.warn("[email] Welcome email skipped: SMTP not configured.");
      }
      return;
    }

    // Atomic reservation: at most one caller gets the row back.
    const { data, error } = await admin
      .from("profiles")
      .update({ welcome_email_sent_at: new Date().toISOString() })
      .eq("id", userId)
      .is("welcome_email_sent_at", null)
      .select("id");

    if (error || !data || data.length === 0) return; // already sent, or no such row

    try {
      const sent = await send(email, firstName);
      if (!sent) throw new Error("welcome email transport unavailable");
    } catch (err) {
      // Release the reservation so the next login can try again.
      try {
        await admin
          .from("profiles")
          .update({ welcome_email_sent_at: null })
          .eq("id", userId);
      } catch {
        /* best effort — swallow */
      }
      Sentry.captureException(err);
    }
  } catch (err) {
    // The whole flow is best-effort and must never surface to the caller.
    Sentry.captureException(err);
  }
}

/** Reset the warn-once latch (tests only). */
export function resetWelcomeWarning(): void {
  warnedMissing = false;
}
