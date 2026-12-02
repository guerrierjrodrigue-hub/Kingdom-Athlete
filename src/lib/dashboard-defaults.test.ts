import { describe, expect, it } from "vitest";
import { DEFAULT_VISIBLE_WIDGETS, reconcileLayout } from "./dashboard-defaults";

const IDS = ["progress", "week-plan", "workout", "habits", "stats", "devotional", "badges"];

describe("reconcileLayout", () => {
  it("an empty saved layout shows only the lean default cards", () => {
    const layout = reconcileLayout([], IDS);
    const visible = layout.filter((e) => !e.hidden).map((e) => e.id);
    expect(visible.sort()).toEqual([...DEFAULT_VISIBLE_WIDGETS].sort());
    expect(layout).toHaveLength(IDS.length);
  });
  it("keeps what the user saved, including cards they chose to show", () => {
    const saved = [{ id: "badges", hidden: false }, { id: "workout", hidden: true }];
    const layout = reconcileLayout(saved, IDS);
    expect(layout.find((e) => e.id === "badges")?.hidden).toBe(false);
    expect(layout.find((e) => e.id === "workout")?.hidden).toBe(true);
  });
  it("drops stale ids and hides a brand-new non-default card", () => {
    const layout = reconcileLayout([{ id: "gone", hidden: false }], IDS);
    expect(layout.some((e) => e.id === "gone")).toBe(false);
    expect(layout.find((e) => e.id === "stats")?.hidden).toBe(true);
  });
});
