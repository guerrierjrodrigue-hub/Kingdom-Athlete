/**
 * Beta feature switches. Sections set to `false` are hidden from navigation,
 * the dashboard and recommendations, and their routes return 404. Nothing is
 * deleted: code and data stay in place, so flipping a flag back to `true`
 * brings the section back. Kept deliberately tiny — closed beta needs a lean app.
 */
export const FEATURES = {
  /** Community feed + groups (/community). */
  community: false,
  /** Challenges (/challenges) and the active-challenge card. */
  challenges: false,
  /** Daily quests, transformation score and badges cards. */
  gamification: false,
  /** "Go Premium / free trial" prompts in the app shell. */
  premiumPrompts: false,
} as const;
