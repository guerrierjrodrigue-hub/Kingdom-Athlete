# Runbook — Kingdom Athlete

Operational guide for running the production app. Pair with `DEPLOYMENT.md`
(first-time setup) and `INCIDENT.md` (when something is on fire).

## Stack at a glance

- **Hosting:** Vercel (project `kingdom-athlete`), Next.js 16 App Router.
- **Database/Auth:** Supabase (Postgres + RLS).
- **Email:** Resend. **Payments:** Stripe. **Push:** web-push (VAPID).
- **Monitoring:** Sentry. **Analytics:** PostHog (only after consent — Law 25).
- **CI:** GitHub Actions — Lint · Typecheck · Test · Build, and E2E (Playwright).

## Deploying

- Merging to `main` is the source of truth. Production deploys from `main`.
- A production deploy can be (re)triggered on Vercel for the latest `main` commit.
- Every change ships as: branch → PR → green CI → squash-merge → deploy → verify.
- Roll back by promoting the previous READY production deployment in Vercel.

## Database migrations

- Files live in `supabase/migrations/NNNN_name.sql`, applied in order.
- Each migration is **additive** and carries a `ROLLBACK:` comment and a
  `VERIFICATION:` query. Never `DROP TABLE` user data.
- Apply a new migration to the remote project, then record its version row in
  `supabase_migrations.schema_migrations` so the ledger matches the repo.
- When a change was applied directly in production ahead of the repo, add a
  matching, replay-safe migration file (e.g. `drop table if exists …`) so the
  repo reflects reality; do not re-apply it if the database is already current.
- After schema changes, regenerate types:
  `supabase gen types typescript --local > src/types/database.ts`.
- Verify RLS/constraints after applying, e.g.:
  - `select relrowsecurity from pg_class where relname = '<table>';`
  - `select conname from pg_constraint where conrelid = 'public.<table>'::regclass and contype='c';`

## Secrets & environment

- Production env vars live in Vercel (Project → Settings → Environment Variables).
- Required for full function: `NEXT_PUBLIC_SUPABASE_URL`,
  `NEXT_PUBLIC_SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `CRON_SECRET`,
  VAPID trio (`NEXT_PUBLIC_VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`, `VAPID_SUBJECT`),
  Sentry vars, `NEXT_PUBLIC_APP_URL`, `CSP_ENFORCE=1`.
- Beta flag: `APP_FREE_MODE=true` (everyone premium, `/pricing` shows a free
  banner). Flip to `false` and add the Stripe keys before a paid launch.
- Sharing images need `SHARE_SIGNING_SECRET` (an HMAC secret, e.g.
  `openssl rand -hex 32`); without it the share-image API routes return 404
  (fail-closed) — this is intentional.
- Rotate a secret: set the new value in Vercel, redeploy, revoke the old one at
  the provider. Never commit secrets; `.env.example` lists names only.

## Reminders cron

- `GET /api/cron/send-reminders` sends **one** reminder per local day to opted-in
  users, in a morning window (05:00–11:00 local). It is authorized by
  `Authorization: Bearer $CRON_SECRET` and is a no-op if push/admin env is unset.
- On Vercel Hobby the cron runs about once per day — the UI promises a single
  morning reminder, not a precise time.

## Backups

- A weekly GitHub Actions job takes an encrypted `pg_dump` and stores it as a
  30-day artifact. To restore, download the artifact, decrypt, and `psql` it
  into a fresh database (see INCIDENT.md for the recovery path).

## Routine checks

- CI green on `main`. Sentry has no new unresolved issues.
- `npm audit --omit=dev` has no High/Critical (moderates from the Sentry/glob
  chain are tracked, fixed by a future `@sentry/nextjs` major bump).
- Account deletion and data export (`/api/account/export`) still work.
