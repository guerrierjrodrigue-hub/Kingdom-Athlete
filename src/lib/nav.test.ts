import { describe, it, expect } from "vitest";
import { getNavGroups, getMobileNavItems, getMobileMenuItems } from "@/lib/nav";
import { getPurposeNavItems, getSpiritualNavItem } from "@/lib/personalization";
import type { ActivityMode } from "@/lib/activity";

function menuHrefs(mode: ActivityMode | null): string[] {
  return getMobileMenuItems(getPurposeNavItems(), mode).map((i) => i.href);
}

function bodyHrefs(mode: ActivityMode | null): string[] {
  const groups = getNavGroups(getPurposeNavItems(), mode);
  const body = groups.find((g) => g.id === "body");
  return (body?.items ?? []).map((i) => i.href);
}

describe("nav visibility by activity mode", () => {
  it("strength sees Fitness, not Course", () => {
    const hrefs = bodyHrefs("strength");
    expect(hrefs).toContain("/fitness");
    expect(hrefs).not.toContain("/course");
    expect(hrefs).toContain("/nutrition");
  });

  it("running sees Course, not Fitness", () => {
    const hrefs = bodyHrefs("running");
    expect(hrefs).toContain("/course");
    expect(hrefs).not.toContain("/fitness");
    expect(hrefs).toContain("/nutrition");
  });

  it("both sees Fitness and Course", () => {
    const hrefs = bodyHrefs("both");
    expect(hrefs).toContain("/fitness");
    expect(hrefs).toContain("/course");
  });

  it("an unset mode shows both so the choice stays discoverable", () => {
    const hrefs = bodyHrefs(null);
    expect(hrefs).toContain("/fitness");
    expect(hrefs).toContain("/course");
  });

  it("every mode keeps the shared pillars (mind, habits, purpose)", () => {
    for (const mode of ["strength", "running", "both", null] as const) {
      const ids = getNavGroups(getPurposeNavItems(), mode).map((g) => g.id);
      expect(ids).toEqual(expect.arrayContaining(["mind", "habits", "purpose"]));
    }
  });

  it("the mobile Body shortcut points at the mode's home", () => {
    const run = getMobileNavItems(getSpiritualNavItem(), "running").map((i) => i.href);
    expect(run).toContain("/course");
    expect(run).not.toContain("/fitness");
    const strength = getMobileNavItems(getSpiritualNavItem(), "strength").map((i) => i.href);
    expect(strength).toContain("/fitness");
  });
});

describe("mobile 'More' menu reaches every section", () => {
  // The sidebar is hidden on mobile, so this menu is the only full index. It
  // must expose every pillar item and standalone destination, whatever the mode.
  const UNIVERSAL = [
    "/dashboard",
    "/nutrition",
    "/focus",
    "/journal",
    "/habits",
    "/spiritual",
    "/spiritual/bible",
    "/feedback",
    "/profile",
  ];

  for (const mode of ["strength", "running", "both", null] as const) {
    it(`mode ${mode ?? "unset"} exposes every universal section`, () => {
      const hrefs = menuHrefs(mode);
      expect(hrefs).toEqual(expect.arrayContaining(UNIVERSAL));
      // No duplicate entries in the flattened menu.
      expect(new Set(hrefs).size).toBe(hrefs.length);
    });
  }

  it("includes the body routes that match the activity mode", () => {
    expect(menuHrefs("strength")).toContain("/fitness");
    expect(menuHrefs("strength")).not.toContain("/course");
    expect(menuHrefs("running")).toContain("/course");
    expect(menuHrefs("running")).not.toContain("/fitness");
    for (const mode of ["both", null] as const) {
      expect(menuHrefs(mode)).toContain("/fitness");
      expect(menuHrefs(mode)).toContain("/course");
    }
  });
});

describe("mobile bottom bar is simple and clearly named", () => {
  it("has four tabs: Home, Train, Eat, Faith (plus the Menu button)", () => {
    const items = getMobileNavItems(getSpiritualNavItem(), null);
    expect(items.map((i) => i.href)).toEqual(["/dashboard", "/fitness", "/nutrition", "/spiritual"]);
    expect(items.map((i) => i.labelKey)).toEqual(["nav.home", "nav.train", "nav.eat", "nav.faith"]);
  });
});

describe("beta feature switches hide unfinished sections", () => {
  it("Community and Challenges are not in the menu while hidden", () => {
    const hrefs = menuHrefs(null);
    expect(hrefs).not.toContain("/community");
    expect(hrefs).not.toContain("/challenges");
    const ids = getNavGroups(getPurposeNavItems(), null).map((g) => g.id);
    expect(ids).not.toContain("community");
  });
});
