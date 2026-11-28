/**
 * Password rules shared by sign-up and reset. Kept in a plain module (not the
 * "use server" actions file) so the rule is unit-testable and can't drift.
 */

/** Minimum length for a new password (sign-up and reset). */
export const MIN_PASSWORD_LENGTH = 10;

/** True when a candidate password meets the minimum length. */
export function isPasswordLongEnough(password: string): boolean {
  return password.length >= MIN_PASSWORD_LENGTH;
}
