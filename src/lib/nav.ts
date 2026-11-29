import type { LucideIcon } from "lucide-react";
import type { DictionaryKey } from "@/i18n/dictionaries/en";
import { showsRunning, showsStrength, type ActivityMode } from "@/lib/activity";
import {
  LayoutDashboard,
  Dumbbell,
  Apple,
  Brain,
  Timer,
  NotebookPen,
  Repeat,
  Users,
  Trophy,
  User,
  Compass,
  Footprints,
  MessageSquarePlus,
} from "lucide-react";

export interface NavItem {
  href: string;
  label: string;
  /** Dictionary key used to translate `label` — see `@/i18n/dictionaries/en`. */
  labelKey?: DictionaryKey;
  icon: LucideIcon;
}

export interface NavGroup {
  id: string;
  label: string;
  labelKey?: DictionaryKey;
  icon: LucideIcon;
  items: NavItem[];
}

/** Always shown above the pillar groups. */
export const dashboardNavItem: NavItem = {
  href: "/dashboard",
  label: "Dashboard",
  labelKey: "nav.dashboard",
  icon: LayoutDashboard,
};

/**
 * Navigation grouped into the app's 5 Life Pillars. The Purpose pillar's items
 * adapt to the signed-in user's identities — see `getPurposeNavItems` in
 * `@/lib/personalization` — but always include Spiritual + Bible.
 */
export function getNavGroups(purposeItems: NavItem[], mode?: ActivityMode | null): NavGroup[] {
  // Body items follow the activity mode (A1): Fitness for strength/both,
  // Course for running/both; an unset mode shows both so it stays discoverable.
  const bodyItems: NavItem[] = [];
  if (showsStrength(mode)) {
    bodyItems.push({ href: "/fitness", label: "Fitness", labelKey: "nav.fitness", icon: Dumbbell });
  }
  if (showsRunning(mode)) {
    bodyItems.push({ href: "/course", label: "Running", labelKey: "nav.course", icon: Footprints });
  }
  bodyItems.push({ href: "/nutrition", label: "Nutrition", labelKey: "nav.nutrition", icon: Apple });

  return [
    {
      id: "body",
      label: "Body",
      labelKey: "nav.body",
      icon: Dumbbell,
      items: bodyItems,
    },
    {
      id: "mind",
      label: "Mind",
      labelKey: "nav.mind",
      icon: Brain,
      items: [
        { href: "/focus", label: "Focus", labelKey: "nav.focus", icon: Timer },
        { href: "/journal", label: "Journal", labelKey: "nav.journal", icon: NotebookPen },
      ],
    },
    {
      id: "habits",
      label: "Habits",
      labelKey: "nav.habits",
      icon: Repeat,
      items: [{ href: "/habits", label: "Habits", labelKey: "nav.habits", icon: Repeat }],
    },
    {
      id: "purpose",
      label: "Purpose",
      labelKey: "nav.purpose",
      icon: Compass,
      items: purposeItems,
    },
    {
      id: "community",
      label: "Community",
      labelKey: "nav.community",
      icon: Users,
      items: [
        { href: "/community", label: "Community", labelKey: "nav.community", icon: Users },
        { href: "/challenges", label: "Challenges", labelKey: "nav.challenges", icon: Trophy },
      ],
    },
  ];
}

/**
 * Flat list of every destination the mobile "More" menu exposes: the dashboard,
 * each pillar group's items (adapting to the activity mode), then the standalone
 * items. Built from getNavGroups so the menu can never drift from the sidebar.
 */
export function getMobileMenuItems(
  purposeItems: NavItem[],
  mode?: ActivityMode | null,
): NavItem[] {
  const groups = getNavGroups(purposeItems, mode);
  return [dashboardNavItem, ...groups.flatMap((g) => g.items), ...getStandaloneNavItems()];
}

/** Cross-cutting items rendered below the pillar groups (not pillar-specific). */
export function getStandaloneNavItems(): NavItem[] {
  return [
    { href: "/feedback", label: "Give feedback", labelKey: "nav.feedback", icon: MessageSquarePlus },
    { href: "/profile", label: "Profile", labelKey: "nav.profile", icon: User },
  ];
}

/**
 * Curated 5-item bottom bar for mobile — one shortcut per pillar. The Purpose
 * slot always points at Spiritual (which contains the Bible), so every user can
 * reach it from the bottom bar.
 */
export function getMobileNavItems(purposeItem: NavItem, mode?: ActivityMode | null): NavItem[] {
  // The Body shortcut points at the mode's home: Course for pure runners,
  // Fitness otherwise (strength, both, or unset).
  const bodyShortcut: NavItem = mode === "running"
    ? { href: "/course", label: "Body", labelKey: "nav.body", icon: Footprints }
    : { href: "/fitness", label: "Body", labelKey: "nav.body", icon: Dumbbell };
  return [
    dashboardNavItem,
    bodyShortcut,
    { href: "/habits", label: "Habits", labelKey: "nav.habits", icon: Repeat },
    purposeItem,
    { href: "/community", label: "Community", labelKey: "nav.community", icon: Users },
  ];
}
