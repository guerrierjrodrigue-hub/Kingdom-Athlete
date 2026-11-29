-- PROPOSED, NOT APPLIED. Additive + replayable migration for complete recipes.
-- Review before use. Nothing in these steps writes to the database.
--
-- ROLLBACK:
--   alter table public.recipes drop column if exists allergens;
--   alter table public.recipes drop column if exists servings;
--   alter table public.recipes drop column if exists allergens_verified;

alter table public.recipes
  add column if not exists allergens text[] not null default '{}',
  add column if not exists servings smallint not null default 1,
  add column if not exists allergens_verified boolean not null default false;

-- Replayable constraints: only added if missing (safe to run many times).
do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'recipes_allergens_valid') then
    alter table public.recipes add constraint recipes_allergens_valid check (
      allergens <@ array['gluten','peanuts','tree_nuts','fish','shellfish',
                         'dairy','eggs','soy','sesame']::text[]
    );
  end if;
  if not exists (select 1 from pg_constraint where conname = 'recipes_servings_positive') then
    alter table public.recipes add constraint recipes_servings_positive check (servings >= 1);
  end if;
end $$;

-- VERIFICATION:
--   select column_name, data_type from information_schema.columns
--     where table_schema='public' and table_name='recipes'
--       and column_name in ('allergens','servings','allergens_verified');
--
-- DISPLAY RULE (bloc G):
--   * Show "Contient : <allergenes>" ONLY when allergens_verified is true.
--   * Otherwise show "Allergenes non verifies" (never imply zero allergens).
--   * A recipe with empty allergens AND allergens_verified = false must NOT be
--     presented as allergen-free.
