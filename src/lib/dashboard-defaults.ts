export interface WidgetEntry {
  id: string;
  hidden: boolean;
}

/**
 * The only cards visible by default. Everything else stays one tap away via the
 * dashboard's "Customize" panel, so the home screen is never overloaded —
 * including for accounts whose saved layout is empty or predates a new card.
 */
export const DEFAULT_VISIBLE_WIDGETS = ["progress", "workout", "habits", "devotional"] as const;

/**
 * Merge a saved layout with the current widget ids: drops stale ids and appends
 * unseen ones — visible only if they are in the lean default set, hidden otherwise.
 */
export function reconcileLayout(saved: WidgetEntry[], ids: string[]): WidgetEntry[] {
  const known = new Set(ids);
  const merged = saved.filter((entry) => known.has(entry.id));
  for (const id of ids) {
    if (!merged.some((entry) => entry.id === id)) {
      merged.push({ id, hidden: !(DEFAULT_VISIBLE_WIDGETS as readonly string[]).includes(id) });
    }
  }
  return merged;
}
