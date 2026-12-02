import type { LucideIcon } from "lucide-react";
import type { DictionaryKey } from "@/i18n/dictionaries/en";
import { showsRunning, showsStrength, type ActivityMode } from "@/lib/activity";
import { FEATURES } from "@/lib/features";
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
    ...(FEATURES.community || FEATURES.challenges
      ? [
          {
            id: "community",
            label: "Community",
            labelKey: "nav.community" as const,
            icon: Users,
            items: [
              ...(FEATURES.community
                ? [{ href: "/community", label: "Community", labelKey: "nav.community" as const, icon: Users }]
                : []),
              ...(FEATURES.challenges
                ? [{ href: "/challenges", label: "Challenges", labelKey: "nav.challenges" as const, icon: Trophy }]
                : []),
            ],
          },
        ]
      : []),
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
 * Bottom bar for mobile: four plainly named tabs plus the "Menu" button (which
 * opens the full index). Home / Train / Eat / Faith — each says what it is for.
 * Habits, Journal, Focus, Community, etc. stay one tap away in the menu.
 */
export function getMobileNavItems(purposeItem: NavItem, mode?: ActivityMode | null): NavItem[] {
  // The Train tab points at the mode's home: Course for pure runners,
  // Fitness otherwise (strength, both, or unset).
  const trainTab: NavItem = mode === "running"
    ? { href: "/course", label: "Train", labelKey: "nav.train", icon: Footprints }
    : { href: "/fitness", label: "Train", labelKey: "nav.train", icon: Dumbbell };
  return [
    { ...dashboardNavItem, label: "Home", labelKey: "nav.home" },
    trainTab,
    { href: "/nutrition", label: "Eat", labelKey: "nav.eat", icon: Apple },
    // Always Spiritual (which contains the Bible), so every user can reach it.
    { ...purposeItem, label: "Faith", labelKey: "nav.faith" },
  ];
}
