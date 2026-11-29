-- PROPOSED, NOT APPLIED. Additive migration for complete recipes (step 1 pilot).
-- Review before use. Nothing in this step writes to the database.
--
-- ROLLBACK:
--   alter table public.recipes drop column if exists allergens;
--   alter table public.recipes drop column if exists servings;

alter table public.recipes
  add column if not exists allergens text[] not null default '{}',
  add column if not exists servings smallint not null default 1;

alter table public.recipes
  add constraint recipes_allergens_valid check (
    allergens <@ array['gluten','peanuts','tree_nuts','fish','shellfish',
                       'dairy','eggs','soy','sesame']::text[]
  );

alter table public.recipes
  add constraint recipes_servings_positive check (servings >= 1);

-- VERIFICATION:
--   select column_name, data_type from information_schema.columns
--     where table_schema='public' and table_name='recipes'
--       and column_name in ('allergens','servings');
