import { describe, it, expect } from "vitest";
import en from "@/i18n/dictionaries/en";
import fr from "@/i18n/dictionaries/fr";
import { allergenLabels, allergenNotice } from "./allergens";

describe("allergenLabels", () => {
  it("returns labels in canonical order, not input order", () => {
    expect(allergenLabels(["sesame", "gluten", "dairy"], en)).toEqual([
      "gluten",
      "milk",
      "sesame",
    ]);
  });

  it("ignores unknown codes (never renders a raw token)", () => {
    expect(allergenLabels(["gluten", "not_an_allergen"], en)).toEqual(["gluten"]);
  });

  it("localizes to French", () => {
    expect(allergenLabels(["dairy", "tree_nuts", "eggs", "soy"], fr)).toEqual([
      "noix",
      "lait",
      "œufs",
      "soya",
    ]);
  });

  it("is empty for an empty list", () => {
    expect(allergenLabels([], en)).toEqual([]);
  });
});

describe("allergenNotice", () => {
  it("verified + list → 'Contains: …', no title", () => {
    const n = allergenNotice(true, ["dairy", "gluten"], en);
    expect(n).toEqual({ verified: true, title: null, line: "Contains: gluten, milk" });
  });

  it("verified + list (fr) → 'Contient : …'", () => {
    const n = allergenNotice(true, ["soy"], fr);
    expect(n.title).toBeNull();
    expect(n.line).toBe("Contient : soya");
  });

  it("unverified + list → title + 'May contain: …'", () => {
    const n = allergenNotice(false, ["peanuts", "fish"], en);
    expect(n.verified).toBe(false);
    expect(n.title).toBe("Allergens not verified");
    expect(n.line).toBe("May contain: peanuts, fish");
  });

  it("unverified + list (fr) → 'Allergènes non vérifiés' + 'Pourrait contenir : …'", () => {
    const n = allergenNotice(false, ["dairy"], fr);
    expect(n.title).toBe("Allergènes non vérifiés");
    expect(n.line).toBe("Pourrait contenir : lait");
  });

  it("unverified + EMPTY → generic 'may contain', never implies allergen-free", () => {
    const en0 = allergenNotice(false, [], en);
    expect(en0.title).toBe("Allergens not verified");
    expect(en0.line).toBe("May contain allergens.");
    expect(en0.line.toLowerCase()).not.toContain("free");

    const fr0 = allergenNotice(false, [], fr);
    expect(fr0.line).toBe("Pourrait contenir des allergènes.");
    expect(fr0.line.toLowerCase()).not.toContain("sans allergène");
  });

  it("verified + EMPTY → neutral, never implies allergen-free", () => {
    const n = allergenNotice(true, [], fr);
    expect(n.line).toBe("Aucun allergène majeur recensé.");
    expect(n.line.toLowerCase()).not.toContain("sans allergène");
  });
});
