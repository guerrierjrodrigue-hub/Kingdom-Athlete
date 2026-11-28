# Incident response — Kingdom Athlete

A short, practical playbook for when production is degraded or a data/security
incident is suspected. Québec **Law 25** applies to personal-data incidents.

## 0. First 15 minutes

1. **Declare.** Note the start time (UTC), who is on it, and a one-line summary.
2. **Assess scope:** which users, what data, is it ongoing or contained.
3. **Communicate:** keep a running timeline (this doc or an issue). Decide if
   users must be told (see §4).
4. **Stop the bleeding** before root-causing (see §1).

## 1. Stabilize

- **Bad deploy / regression:** in Vercel, promote the previous READY production
  deployment (instant rollback). Confirm the site recovers.
- **Database issue:** check Supabase status and logs. If a migration caused it,
  apply the migration's documented `ROLLBACK:` statements. Never drop user data.
- **Abuse / spam:** the DB enforces per-user limits (30 habits, 10 prayers/day,
  20 posts/day, 5 feedback/hour, daily XP cap). Tighten at the DB if needed.
- **Leaked secret:** rotate it immediately in Vercel + the provider, redeploy,
  revoke the old value. Treat any exposed `SUPABASE_SERVICE_ROLE_KEY` as a
  full-access breach — rotate and review access logs.
- **Push/cron runaway:** unset the push/VAPID env or `CRON_SECRET` to disable
  `/api/cron/send-reminders` (it fails closed without the secret).

## 2. Data recovery

- Restore from the latest weekly encrypted `pg_dump` artifact (GitHub Actions,
  30-day retention): download → decrypt → `psql` into a staging database first,
  verify, then cut over. Prefer point-forward fixes over destructive restores.

## 3. Root cause & fix

- Reproduce in demo mode or a staging/preview deploy. Add a regression test
  (unit or E2E) that fails on the bug, then fix, then ship through the normal
  branch → PR → CI → merge → deploy → verify pipeline.

## 4. Law 25 / privacy incidents

A confidentiality incident involving personal information requires, under Québec
Law 25:

- **Assess risk of serious injury** (sensitivity, likely use, number affected).
- If the risk is serious: **notify the Commission d'accès à l'information (CAI)
  and the affected individuals** promptly, and **log the incident** in the
  register of confidentiality incidents (keep for 5 years).
- Record: what happened, data involved, people affected, mitigation, and the
  notifications sent. Involve the privacy officer / legal before notifying.
- User data is owner-only (RLS) with `ON DELETE CASCADE`; users can export
  (`/api/account/export`) and delete their own data from Profile → Confidentialité.

## 5. After

- Write a short post-incident note: timeline, impact, root cause, fix, and
  follow-ups (owners + dates). File the follow-ups as tasks/issues.
- Update this runbook/playbook if a step was missing or wrong.
