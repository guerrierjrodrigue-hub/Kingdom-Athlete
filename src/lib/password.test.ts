import { describe, it, expect } from "vitest";
import { isPasswordLongEnough, MIN_PASSWORD_LENGTH } from "./password";

describe("isPasswordLongEnough (sign-up / reset)", () => {
  it("the minimum is 10 characters", () => {
    expect(MIN_PASSWORD_LENGTH).toBe(10);
  });

  it("rejects an empty password", () => {
    expect(isPasswordLongEnough("")).toBe(false);
  });

  it("rejects a 9-character password", () => {
    expect(isPasswordLongEnough("123456789")).toBe(false);
  });

  it("accepts a 10-character password", () => {
    expect(isPasswordLongEnough("1234567890")).toBe(true);
  });

  it("accepts a longer password", () => {
    expect(isPasswordLongEnough("a-strong-passphrase")).toBe(true);
  });
});
