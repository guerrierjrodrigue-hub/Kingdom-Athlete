/**
 * Pure helpers for the interval timer's calm "coach" voice. Kept out of the
 * client component so they can be unit tested without a DOM or speechSynthesis.
 */

/**
 * Spoken-phrase variants are stored in the dictionary as a single string, the
 * variants separated by a pipe. Split, trim, and drop any empties.
 */
export function parseVariants(value: string): string[] {
  return (value ?? "")
    .split("|")
    .map((s) => s.trim())
    .filter((s) => s.length > 0);
}

/**
 * Pick the index of the next phrase variant at random, never repeating the one
 * just spoken (unless there is only one variant). `rand` is injectable so the
 * rotation can be tested deterministically.
 */
export function pickVariantIndex(
  count: number,
  lastIndex: number,
  rand: () => number = Math.random,
): number {
  if (count <= 1) return 0;
  const i = Math.floor(rand() * count) % count;
  return i === lastIndex ? (i + 1) % count : i;
}

/** Voice names that signal a higher-quality, more natural voice. */
const NATURAL = /google|natural|enhanced|premium|siri/i;
/** Low-quality "compact" voices to avoid when a better one exists. */
const COMPACT = /compact/i;

function naturalness(name: string): number {
  let score = 0;
  if (NATURAL.test(name)) score += 2;
  if (COMPACT.test(name)) score -= 2;
  return score;
}

function langMatches(lang: string, pref: string): boolean {
  const l = (lang || "").toLowerCase().replace(/_/g, "-");
  if (l === pref || l.startsWith(pref + "-")) return true;
  // A bare two-letter pref ("fr", "en") matches any regional variant.
  return pref.length === 2 && l.startsWith(pref);
}

/** Language preference order per locale: most specific/closest first. */
export function langPrefsFor(locale: "fr" | "en"): string[] {
  return locale === "fr"
    ? ["fr-ca", "fr-fr", "fr"]
    : ["en-ca", "en-us", "en-gb", "en"];
}

/**
 * Choose the best available speech voice for the locale:
 *   - language first: fr-CA, then fr-FR, then any French (en-CA/US/GB/en for EN);
 *   - within the first language tier that has a voice, prefer a natural /
 *     enhanced voice and avoid a "compact" one.
 * Returns null when nothing matches, so the caller keeps the default behaviour.
 */
export function pickVoice(
  voices: SpeechSynthesisVoice[],
  locale: "fr" | "en",
): SpeechSynthesisVoice | null {
  if (!voices || voices.length === 0) return null;
  for (const pref of langPrefsFor(locale)) {
    const matches = voices.filter((v) => langMatches(v.lang, pref));
    if (matches.length === 0) continue;
    // Highest naturalness wins; ties keep the platform's own order.
    return matches.reduce((best, v) =>
      naturalness(v.name) > naturalness(best.name) ? v : best,
    );
  }
  return null;
}
