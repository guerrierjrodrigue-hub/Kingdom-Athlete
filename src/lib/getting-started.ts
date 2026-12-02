export interface GettingStartedStatus {
  workout: boolean;
  habit: boolean;
  journal: boolean;
}

/** Number of finished first steps (0 to 3). */
export function completedSteps(s: GettingStartedStatus): number {
  return [s.workout, s.habit, s.journal].filter(Boolean).length;
}

/** True once every first step is done — the card then disappears for good. */
export function isGettingStartedComplete(s: GettingStartedStatus): boolean {
  return completedSteps(s) === 3;
}
