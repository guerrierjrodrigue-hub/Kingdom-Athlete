import type { Dictionary, DictionaryKey } from "@/i18n/dictionaries/en";

/**
 * Canonical allergen codes stored in `recipes.allergens` (and enforced by the
 * `recipes_allergens_valid` CHECK). The order here is the display order.
 */
export const ALLERGEN_CODES = [
  "gluten",
  "peanuts",
  "tree_nuts",
  "fish",
  "shellfish",
  "dairy",
  "eggs",
  "soy",
  "sesame",
] as const;

export type AllergenCode = (typeof ALLERGEN_CODES)[number];

const LABEL_KEY: Record<AllergenCode, DictionaryKey> = {
  gluten: "nutrition.allergen.gluten",
  peanuts: "nutrition.allergen.peanuts",
  tree_nuts: "nutrition.allergen.treeNuts",
  fish: "nutrition.allergen.fish",
  shellfish: "nutrition.allergen.shellfish",
  dairy: "nutrition.allergen.dairy",
  eggs: "nutrition.allergen.eggs",
  soy: "nutrition.allergen.soy",
  sesame: "nutrition.allergen.sesame",
};

/**
 * Localized allergen labels for the given codes, in canonical display order.
 * Unknown codes are ignored (so a future code can't render a raw token to the
 * user), and the result is de-duplicated by the canonical order.
 */
export function allergenLabels(codes: readonly string[], dict: Dictionary): string[] {
  const present = new Set(codes);
  return ALLERGEN_CODES.filter((c) => present.has(c)).map((c) => dict[LABEL_KEY[c]]);
}

export interface AllergenNotice {
  verified: boolean;
  /** Emphasized heading shown only when the list is unverified. */
  title: string | null;
  /** The sentence shown under the heading. Never claims "allergen-free". */
  line: string;
}

/**
 * Build the allergen notice for a recipe.
 *
 * - unverified → title "Allergens not verified" + "May contain: <list>"
 *   (or a generic "May contain allergens." when the list is empty — never
 *   "allergen-free").
 * - verified → "Contains: <list>" (or "No major allergens recorded." when the
 *   list is empty).
 */
export function allergenNotice(
  verified: boolean,
  codes: readonly string[],
  dict: Dictionary,
): AllergenNotice {
  const labels = allergenLabels(codes, dict);

  if (verified) {
    const line = labels.length
      ? `${dict["nutrition.allergens.contains"]} ${labels.join(", ")}`
      : dict["nutrition.allergens.noneMajor"];
    return { verified: true, title: null, line };
  }

  const line = labels.length
    ? `${dict["nutrition.allergens.mayContain"]} ${labels.join(", ")}`
    : dict["nutrition.allergens.mayContainGeneric"];
  return { verified: false, title: dict["nutrition.allergens.unverifiedTitle"], line };
}
