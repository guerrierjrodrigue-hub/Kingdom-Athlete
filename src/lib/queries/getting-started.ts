import { getAuthedContext } from "@/lib/supabase/auth";
import type { GettingStartedStatus } from "@/lib/getting-started";

/**
 * Which "first steps" the signed-in user has already done. Returns null in
 * demo mode / signed out (the card is simply not shown there).
 */
export async function getGettingStartedStatus(): Promise<GettingStartedStatus | null> {
  const ctx = await getAuthedContext();
  if (!ctx) return null;

  const exists = async (table: string, extra?: (q: any) => any) => { // eslint-disable-line @typescript-eslint/no-explicit-any
    let q = ctx.supabase.from(table).select("*", { count: "exact", head: true }).eq("user_id", ctx.userId);
    if (extra) q = extra(q);
    const { count } = await q;
    return (count ?? 0) > 0;
  };

  const [workouts, runs, habits, journal] = await Promise.all([
    exists("workout_logs"),
    exists("runs"),
    exists("habit_logs", (q) => q.eq("done", true)),
    exists("journal_entries"),
  ]);

  return { workout: workouts || runs, habit: habits, journal };
}
