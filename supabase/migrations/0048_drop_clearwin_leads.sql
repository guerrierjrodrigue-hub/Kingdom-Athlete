-- 0048_drop_clearwin_leads.sql
-- Reconciles the repo with production: the `public.clearwin_leads` table was
-- dropped directly in production on 2026-11-26 (an out-of-band migration; the
-- table was never defined by a repo migration). This file records that change
-- so the migration ledger matches the live schema.
--
-- Replay-safe: `if exists` makes it a no-op when the table is already gone
-- (which it is — verified: to_regclass('public.clearwin_leads') is null).
-- NOT applied by this change — production is already up to date.
--
-- No rollback: the table and its data were removed in production before this
-- file existed; this migration only brings the repo in line and does not
-- recreate anything.

drop table if exists public.clearwin_leads;

-- VERIFICATION (should return null, i.e. the table does not exist):
--   select to_regclass('public.clearwin_leads');
