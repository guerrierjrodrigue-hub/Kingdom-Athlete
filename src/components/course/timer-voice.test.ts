import { describe, it, expect } from "vitest";
import { pickVoice, pickVariantIndex, parseVariants } from "./timer-voice";

/** Minimal SpeechSynthesisVoice stand-in for selection tests. */
function v(name: string, lang: string): SpeechSynthesisVoice {
  return { name, lang, default: false, localService: true, voiceURI: name } as SpeechSynthesisVoice;
}

describe("pickVoice", () => {
  it("returns null for an empty list", () => {
    expect(pickVoice([], "fr")).toBeNull();
  });

  it("returns null when no French voice exists (keep default behaviour)", () => {
    expect(pickVoice([v("Alex", "en-US"), v("Daniel", "en-GB")], "fr")).toBeNull();
  });

  it("prefers fr-CA over fr-FR", () => {
    const voices = [v("Thomas", "fr-FR"), v("Amelie", "fr-CA"), v("Alex", "en-US")];
    expect(pickVoice(voices, "fr")?.lang).toBe("fr-CA");
  });

  it("prefers a natural/enhanced voice within the same language tier", () => {
    const voices = [
      v("Amelie Compact", "fr-CA"),
      v("Google francais canadien", "fr-CA"),
    ];
    expect(pickVoice(voices, "fr")?.name).toBe("Google francais canadien");
  });

  it("avoids a compact voice when a plain one is available", () => {
    const voices = [v("Thomas Compact", "fr-FR"), v("Thomas", "fr-FR")];
    expect(pickVoice(voices, "fr")?.name).toBe("Thomas");
  });

  it("only drops to a lower language tier when the higher tier is empty", () => {
    // No fr-CA present: the enhanced fr-FR voice should win over plain fr-FR.
    const voices = [v("Thomas", "fr-FR"), v("Audrey Enhanced", "fr-FR")];
    expect(pickVoice(voices, "fr")?.name).toBe("Audrey Enhanced");
  });

  it("matches a regional English variant for the English locale", () => {
    const voices = [v("Alex", "en-US"), v("Thomas", "fr-FR")];
    expect(pickVoice(voices, "en")?.lang).toBe("en-US");
  });
});

describe("pickVariantIndex", () => {
  it("returns 0 for a single variant regardless of history", () => {
    expect(pickVariantIndex(1, -1)).toBe(0);
    expect(pickVariantIndex(1, 0)).toBe(0);
  });

  it("never repeats the previous index when there are several variants", () => {
    for (let count = 2; count <= 4; count++) {
      for (let last = 0; last < count; last++) {
        for (let r = 0; r < 1; r += 0.05) {
          const idx = pickVariantIndex(count, last, () => r);
          expect(idx).not.toBe(last);
          expect(idx).toBeGreaterThanOrEqual(0);
          expect(idx).toBeLessThan(count);
        }
      }
    }
  });

  it("uses the random draw when it does not collide with the last index", () => {
    // rand -> 0 picks index 0; with last=1 and count=2 that is allowed as-is.
    expect(pickVariantIndex(2, 1, () => 0)).toBe(0);
    // rand -> 0 but last=0 must roll forward to 1.
    expect(pickVariantIndex(2, 0, () => 0)).toBe(1);
  });
});

describe("parseVariants", () => {
  it("splits on the pipe and trims", () => {
    expect(parseVariants("On y va.|Respire bien.")).toEqual(["On y va.", "Respire bien."]);
    expect(parseVariants("  a  |  b  |  ")).toEqual(["a", "b"]);
  });

  it("handles a single variant and empty input", () => {
    expect(parseVariants("Seul.")).toEqual(["Seul."]);
    expect(parseVariants("")).toEqual([]);
  });
});
