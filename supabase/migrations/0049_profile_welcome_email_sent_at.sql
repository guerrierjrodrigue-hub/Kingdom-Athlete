-- 0049_profile_welcome_email_sent_at.sql
-- Additive: tracks when the one-time Google welcome email was sent, so it is
-- sent at most once per account (reserved atomically before sending).
--
-- Column privileges (continues the 0040 model): the signed-in `authenticated`
-- role holds UPDATE only on the whitelisted profile columns from 0040 — and
-- this new column is NOT in that whitelist, so a user cannot set or clear it.
-- It is written only by the service-role client from the server (the auth
-- callback). A belt-and-suspenders revoke is included in case any table-level
-- UPDATE grant is reintroduced later.
--
-- ROLLBACK:
--   alter table public.profiles drop column if exists welcome_email_sent_at;

alter table public.profiles
  add column if not exists welcome_email_sent_at timestamptz;

-- Never grant UPDATE(welcome_email_sent_at) to authenticated/anon/public.
revoke update (welcome_email_sent_at) on public.profiles from public, anon, authenticated;

-- VERIFICATION:
--   select column_name, data_type, is_nullable from information_schema.columns
--     where table_schema='public' and table_name='profiles'
--       and column_name='welcome_email_sent_at';   -- timestamptz, YES
--   -- authenticated must have NO update privilege on the column:
--   select 1 from information_schema.column_privileges
--     where table_name='profiles' and column_name='welcome_email_sent_at'
--       and grantee='authenticated' and privilege_type='UPDATE';   -- 0 rows
