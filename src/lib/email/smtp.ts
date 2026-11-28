import nodemailer, { type Transporter } from "nodemailer";

/**
 * Minimal SMTP transport for transactional email, configured entirely from
 * environment variables. When any variable is missing the app sends nothing
 * and does not throw — email is a best-effort side effect, never a hard
 * dependency of a request.
 *
 *   SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, MAIL_FROM
 */
export interface SmtpConfig {
  host: string;
  port: number;
  user: string;
  pass: string;
  from: string;
}

/** Read the SMTP config from the environment, or null if anything is missing. */
export function readSmtpConfig(env: NodeJS.ProcessEnv = process.env): SmtpConfig | null {
  const host = env.SMTP_HOST?.trim();
  const portRaw = env.SMTP_PORT?.trim();
  const user = env.SMTP_USER?.trim();
  const pass = env.SMTP_PASS;
  const from = env.MAIL_FROM?.trim();
  const port = Number(portRaw);
  if (!host || !portRaw || !Number.isFinite(port) || port <= 0 || !user || !pass || !from) {
    return null;
  }
  return { host, port, user, pass, from };
}

/** Whether a complete SMTP config is present. */
export function isSmtpConfigured(env: NodeJS.ProcessEnv = process.env): boolean {
  return readSmtpConfig(env) !== null;
}

let warned = false;

/** Reset the one-time warning latch (tests only). */
export function resetSmtpWarning(): void {
  warned = false;
}

/**
 * Build a nodemailer transport from the environment, or null when unconfigured
 * (logging a single warning the first time, so logs are not spammed).
 */
export function createSmtpTransport(env: NodeJS.ProcessEnv = process.env): Transporter | null {
  const cfg = readSmtpConfig(env);
  if (!cfg) {
    if (!warned) {
      warned = true;
      console.warn(
        "[email] SMTP is not configured (SMTP_HOST/PORT/USER/PASS, MAIL_FROM). Skipping all sends.",
      );
    }
    return null;
  }
  return nodemailer.createTransport({
    host: cfg.host,
    port: cfg.port,
    // 465 is implicit TLS; other ports use STARTTLS upgrade.
    secure: cfg.port === 465,
    auth: { user: cfg.user, pass: cfg.pass },
  });
}

/** The From address, or null when unconfigured. */
export function mailFrom(env: NodeJS.ProcessEnv = process.env): string | null {
  return readSmtpConfig(env)?.from ?? null;
}
