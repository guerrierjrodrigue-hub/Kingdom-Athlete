-- 0050_recipes_allergens_servings.sql
--
-- ALREADY APPLIED IN PRODUCTION (2026-12-01) ahead of the repo. This file is
-- the matching, replay-safe record so the migration ledger reflects reality
-- (see docs/RUNBOOK.md › "Database migrations"). Everything here is guarded
-- (add column if not exists / DO block / create table if not exists), so
-- re-running it against the live project is a no-op and touches no data.
--
-- Additive: per-recipe allergen metadata + serving count, shown on the recipe
-- page with an "approximate values" caution. `allergens_verified` stays false
-- until a human confirms a recipe's allergens, so the UI says "not verified /
-- may contain" rather than implying an allergen-free dish. A full snapshot of
-- the table was taken first (recipes_backup_20261201).
--
-- ROLLBACK:
--   alter table public.recipes drop constraint if exists recipes_allergens_valid;
--   alter table public.recipes drop constraint if exists recipes_servings_positive;
--   alter table public.recipes drop column if exists allergens;
--   alter table public.recipes drop column if exists servings;
--   alter table public.recipes drop column if exists allergens_verified;
--   -- recipes_backup_20261201 is kept deliberately; drop it only once the
--   -- change is confirmed good: drop table if exists public.recipes_backup_20261201;

-- Pre-change safety snapshot of the whole table.
create table if not exists public.recipes_backup_20261201 as
  select * from public.recipes;

alter table public.recipes
  add column if not exists allergens text[] not null default '{}',
  add column if not exists servings smallint not null default 1,
  add column if not exists allergens_verified boolean not null default false;

-- Constraints added idempotently (add constraint has no IF NOT EXISTS).
do $$
begin
  if not exists (
    select 1 from pg_constraint
    where conrelid = 'public.recipes'::regclass and conname = 'recipes_allergens_valid'
  ) then
    alter table public.recipes
      add constraint recipes_allergens_valid
      check (allergens <@ array[
        'gluten','peanuts','tree_nuts','fish','shellfish','dairy','eggs','soy','sesame'
      ]::text[]);
  end if;

  if not exists (
    select 1 from pg_constraint
    where conrelid = 'public.recipes'::regclass and conname = 'recipes_servings_positive'
  ) then
    alter table public.recipes
      add constraint recipes_servings_positive check (servings >= 1);
  end if;
end $$;

-- VERIFICATION:
--   select column_name, udt_name, is_nullable, column_default
--     from information_schema.columns
--     where table_schema='public' and table_name='recipes'
--       and column_name in ('allergens','servings','allergens_verified');
--     -- allergens _text NO '{}'::text[] | servings int2 NO 1 | allergens_verified bool NO false
--   select conname from pg_constraint
--     where conrelid='public.recipes'::regclass and contype='c'
--       and conname in ('recipes_allergens_valid','recipes_servings_positive');  -- 2 rows
--   select to_regclass('public.recipes_backup_20261201') is not null;  -- true
