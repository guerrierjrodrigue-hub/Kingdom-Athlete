import { describe, it, expect } from "vitest";
import en from "./dictionaries/en";
import fr from "./dictionaries/fr";
import { parseVariants } from "../components/course/timer-voice";

/**
 * The interval timer's spoken coach cues must stay calm and clean: no em-dash
 * (renders oddly and reads harsh), no emoji, and enough variants to rotate
 * without repeating. Every `course.voice.*` key is checked in both languages.
 */
const EM_DASH = "—";
const EMOJI = /\p{Extended_Pictographic}/u;

// Minimum variants per cue (halfway is intentionally a single phrase).
const MIN_VARIANTS: Record<string, number> = {
  "course.voice.warmup": 2,
  "course.voice.run": 2,
  "course.voice.walk": 2,
  "course.voice.cooldown": 2,
  "course.voice.finished": 2,
  "course.voice.halfway": 1,
};

const dicts = { en, fr } as const;

describe("timer coach voice phrases", () => {
  it("covers exactly the expected voice keys", () => {
    for (const dict of Object.values(dicts)) {
      const keys = Object.keys(dict).filter((k) => k.startsWith("course.voice.")).sort();
      expect(keys).toEqual(Object.keys(MIN_VARIANTS).sort());
    }
  });

  for (const [lang, dict] of Object.entries(dicts)) {
    for (const [key, min] of Object.entries(MIN_VARIANTS)) {
      it(`${lang} ${key}: no em-dash, no emoji, >= ${min} variant(s)`, () => {
        const raw = (dict as Record<string, string>)[key];
        expect(raw, `${key} missing in ${lang}`).toBeTypeOf("string");
        expect(raw.includes(EM_DASH), `${key} contains an em-dash`).toBe(false);
        expect(EMOJI.test(raw), `${key} contains an emoji`).toBe(false);
        const variants = parseVariants(raw);
        expect(variants.length).toBeGreaterThanOrEqual(min);
        for (const variant of variants) {
          expect(variant.length).toBeGreaterThan(0);
        }
      });
    }
  }

  it("uses distinct wording per language", () => {
    for (const key of Object.keys(MIN_VARIANTS)) {
      expect((fr as Record<string, string>)[key]).not.toBe((en as Record<string, string>)[key]);
    }
  });
});
