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

- `.github/workflows/backup.yml` runs weekly (Mondays 05:17 UTC, plus on
  demand). It takes an encrypted custom-format `pg_dump`
  (`--no-owner --no-privileges -Fc`) and stores it as a 30-day artifact named
  `db-backup-<stamp>`. Secrets: `SUPABASE_DB_URL` (direct connection) and
  `BACKUP_PASSPHRASE` (AES-256). Keep `BACKUP_PASSPHRASE` somewhere safe and
  separate: without it the backup cannot be restored.
- **What is covered:** the `public` application schema and the Supabase `auth`
  schema, with data. The monthly restore test confirms `auth.users` restores
  (3 users at last run), so the core account records are in the dump.
- **Not fully covered / caveats** (seen in the restore test):
  - **Supabase Storage files** are NOT in a `pg_dump`: only database rows are,
    not the objects in storage buckets. Recover files separately.
  - **RLS policies bound to Supabase roles** (`authenticated`, `anon`) do not
    recreate on a bare Postgres that lacks those roles: the test restores 128
    of 135 `public` policies for that reason. On a real Supabase target the
    roles exist, so all policies apply. The same goes for the `supabase_vault`
    extension and other managed extensions, which a stock container lacks.
  - For a full project rebuild, prefer Supabase's own project backups / PITR;
    this `pg_dump` is the application-data safety net.

## Restore (restauration)

### Automated monthly test

- `.github/workflows/restore-test.yml` proves the backup is restorable. It runs
  on the 1st of each month (06:37 UTC) and on demand (`workflow_dispatch`).
- It downloads the latest successful backup artifact, decrypts it with the
  `BACKUP_PASSPHRASE` secret, restores it into a **throwaway Postgres 17 service
  container**, and writes the restored database's shape to the run summary:
  per-table row counts for `public`, `auth.users` (or a clear note that `auth`
  is absent), and the counts of RLS policies, functions and triggers. It
  **fails** if `public` has fewer than 40 tables or no tables, and deletes the
  decrypted dump at the end. It never reads `SUPABASE_DB_URL`, so it cannot
  touch production.
- Run it on demand: Actions tab → "Restore test" → **Run workflow**, or
  `gh workflow run restore-test.yml`. Read the result in the run's **Summary**.
- The passphrase and the decrypted dump are never printed (no `set -x`, no echo
  of secrets).

### Manual emergency restore

Restore into a **disposable local database**, never into production. From a
machine with `gh` (repo access), `gpg`, `docker` and the Postgres 17 client:

```bash
# 1. Latest successful backup artifact
RUN_ID=$(gh run list --workflow backup.yml --status success --limit 1 \
  --json databaseId --jq '.[0].databaseId')
gh run download "$RUN_ID" --dir ./backup

# 2. Decrypt (enter BACKUP_PASSPHRASE at the prompt; do not paste it inline)
gpg --pinentry-mode loopback -o backup.dump -d ./backup/*/*.dump.gpg

# 3. Throwaway Postgres 17 (matches Supabase's major version)
docker run -d --name restore-test \
  -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=restore -p 5432:5432 postgres:17

# 4. Restore (benign errors about missing supabase_* roles / extensions and the
#    auth schema are expected; --no-owner --no-privileges skips ACL noise)
pg_restore --no-owner --no-privileges \
  --dbname "postgresql://postgres:postgres@localhost:5432/restore" backup.dump

# 5. Inspect, then clean up
psql "postgresql://postgres:postgres@localhost:5432/restore" \
  -c "select count(*) from information_schema.tables where table_schema='public';"
rm -f backup.dump && docker rm -f restore-test
```

To rebuild a real Supabase project, restore the `public` schema this way, then
recover Auth and Storage through Supabase's own backup/PITR (the `pg_dump` does
not include them).

## Monitoring & error alerts (Sentry)

- Sentry is wired via `instrumentation.ts` (server/edge) and
  `instrumentation-client.ts` (browser). Both no-op unless a DSN is set, so a
  missing DSN never breaks the app — it just means no events are sent.
- **Required Vercel env var** to actually receive errors:
  `NEXT_PUBLIC_SENTRY_DSN` (read by both client and server; the server also
  accepts `SENTRY_DSN` as a fallback). Set it in Vercel → Project → Settings →
  Environment Variables for Production; redeploy to pick it up. Never commit the
  value — `.env.example` lists names only.
- **Optional, build-time only** (source-map upload for readable stack traces):
  `SENTRY_ORG`, `SENTRY_PROJECT`, `SENTRY_AUTH_TOKEN`. Without them the build
  proceeds unchanged and errors are still captured — just with minified frames.

### Testing the Sentry alert

An **admin-only** diagnostic route raises a deliberate error so you can confirm
production errors reach Sentry. It is invisible to everyone else:

- `GET /api/admin/sentry-test` returns **404** to anonymous users, non-admins,
  and in demo mode (no Supabase). It is never a user-facing endpoint.
- For a signed-in admin (`profiles.is_admin = true`) it captures an exception
  (`source: admin-sentry-test`), flushes, then throws — exercising the full
  path, including `instrumentation.ts`'s `onRequestError`.

Procedure:
1. Confirm `NEXT_PUBLIC_SENTRY_DSN` is set in Vercel Production and the latest
   `main` is deployed.
2. Sign in as an admin account, then visit `https://<prod-domain>/api/admin/sentry-test`
   (a 500 response is expected — that IS the test).
3. Within a minute, the error appears in Sentry → Issues, titled "Sentry test
   error — deliberate…". If an alert rule is configured, confirm the alert fires
   (email/Slack). Resolve the issue afterwards so it does not linger.
4. If nothing arrives: re-check the DSN in Vercel, that the deploy picked it up,
   and that no ad-blocker is clipping the browser tunnel (the server route does
   not depend on the browser, so prefer this route for a clean server-side test).

## Routine checks

- CI green on `main`. Sentry has no new unresolved issues.
- `npm audit --omit=dev` has no High/Critical (moderates from the Sentry/glob
  chain are tracked, fixed by a future `@sentry/nextjs` major bump).
- Account deletion and data export (`/api/account/export`) still work.
