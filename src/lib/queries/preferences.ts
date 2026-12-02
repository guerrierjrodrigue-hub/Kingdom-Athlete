import { getAuthedContext } from "@/lib/supabase/auth";

export interface UserPreferences {
  dashboardLayout: { id: string; hidden: boolean }[];
}

/**
 * A lean default: only the essentials are visible on first load. Everything
 * else stays one tap away via the dashboard's "Customize" toggle.
 */
const DEFAULT_PREFERENCES: UserPreferences = {
  dashboardLayout: [],
};

/** The signed-in user's saved dashboard layout (default when unconfigured). */
export async function getUserPreferences(): Promise<UserPreferences> {
  const ctx = await getAuthedContext();
  if (!ctx) return DEFAULT_PREFERENCES;

  const { data } = await ctx.supabase
    .from("user_preferences")
    .select("*")
    .eq("user_id", ctx.userId)
    .single();

  if (!data) return DEFAULT_PREFERENCES;
  return { dashboardLayout: data.dashboard_layout ?? [] };
}
