import { describe, expect, it } from "vitest";
import { completedSteps, isGettingStartedComplete } from "./getting-started";

describe("getting started", () => {
  it("counts finished steps", () => {
    expect(completedSteps({ workout: false, habit: false, journal: false })).toBe(0);
    expect(completedSteps({ workout: true, habit: false, journal: true })).toBe(2);
  });
  it("is complete only when all three are done", () => {
    expect(isGettingStartedComplete({ workout: true, habit: true, journal: false })).toBe(false);
    expect(isGettingStartedComplete({ workout: true, habit: true, journal: true })).toBe(true);
  });
});
