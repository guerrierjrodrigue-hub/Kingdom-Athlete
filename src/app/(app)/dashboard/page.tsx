import type { Metadata } from "next";
import { Topbar } from "@/components/layout/topbar";
import { Greeting } from "@/components/dashboard/greeting";
import { DevotionalCard } from "@/components/dashboard/devotional-card";
import { WorkoutCard } from "@/components/dashboard/workout-card";
import { WeekPlanCard } from "@/components/dashboard/week-plan-card";
import { HabitsCard } from "@/components/dashboard/habits-card";
import { StatsCard } from "@/components/dashboard/stats-card";
import { ProgressCard } from "@/components/dashboard/progress-card";
import { BadgesCard } from "@/components/dashboard/badges-card";
import { ChallengeCard } from "@/components/dashboard/challenge-card";
import { DailyQuestsCard } from "@/components/dashboard/daily-quests-card";
import { TransformationScoreCard } from "@/components/dashboard/transformation-score-card";
import { RecommendationsCard } from "@/components/dashboard/recommendations-card";
import { QuoteOfDayCard } from "@/components/dashboard/quote-of-day-card";
import { DashboardGrid } from "@/components/dashboard/dashboard-grid";
import { ChooseModeCard } from "@/components/dashboard/choose-mode-card";
import { NutritionCard } from "@/components/dashboard/nutrition-card";
import { FEATURES } from "@/lib/features";
import { GettingStartedCard } from "@/components/dashboard/getting-started-card";
import { getGettingStartedStatus } from "@/lib/queries/getting-started";
import { isGettingStartedComplete } from "@/lib/getting-started";
import { getUserPreferences } from "@/lib/queries/preferences";
import { getCurrentUser } from "@/lib/queries/profile";
import { getLocale } from "@/lib/locale";
import { getDictionary } from "@/i18n/get-dictionary";
import { timed } from "@/lib/perf";

export async function generateMetadata(): Promise<Metadata> {
  const dict = await getDictionary(await getLocale());
  return {
    title: dict["meta.dashboard"],
  };
}

export default async function DashboardPage() {
  const locale = await getLocale();
  const [{ dashboardLayout }, dict, user, gettingStarted] = await timed("dashboard", () =>
    Promise.all([getUserPreferences(), getDictionary(locale), getCurrentUser(), getGettingStartedStatus()]),
  );
  // Brand-new users (real accounts only) see the checklist until the three basics
  // are done. The grid itself is lean for everyone (see dashboard-defaults).
  const isNewUser = gettingStarted !== null && !isGettingStartedComplete(gettingStarted);
  const workoutHref = user.primaryActivity === "running" ? "/course" : "/fitness";

  const widgets = [
    { id: "progress", label: dict["dashboard.progress"], node: <ProgressCard /> },
    { id: "week-plan", label: dict["dashboard.weekPlan"], node: <WeekPlanCard /> },
    { id: "workout", label: dict["dashboard.todaysWorkout"], node: <WorkoutCard /> },
    { id: "habits", label: dict["dashboard.todaysHabits"], node: <HabitsCard /> },
    { id: "stats", label: dict["dashboard.todaysActivity"], node: <StatsCard /> },
    { id: "devotional", label: dict["dashboard.devotional"], node: <DevotionalCard /> },
    { id: "quote-of-day", label: dict["dashboard.quoteOfDay"], node: <QuoteOfDayCard /> },
    ...(FEATURES.gamification ? [{ id: "daily-quests", label: dict["dashboard.dailyQuests"], node: <DailyQuestsCard /> }] : []),
    ...(FEATURES.gamification ? [{ id: "transformation-score", label: dict["dashboard.transformationScore"], node: <TransformationScoreCard /> }] : []),
    ...(FEATURES.challenges ? [{ id: "challenge", label: dict["dashboard.activeChallenge"], node: <ChallengeCard /> }] : []),
    { id: "recommendations", label: dict["dashboard.recommended"], node: <RecommendationsCard /> },
    ...(FEATURES.gamification ? [{ id: "badges", label: dict["dashboard.achievements"], node: <BadgesCard /> }] : []),
  ];

  return (
    <>
      <Topbar />
      <main id="contenu" className="mx-auto w-full max-w-5xl flex-1 px-4 py-6 sm:px-6">
        <Greeting />
        {!user.primaryActivity && (
          <div className="mt-6">
            <ChooseModeCard dict={dict} />
          </div>
        )}
        {isNewUser && gettingStarted && (
          <div className="mt-6">
            <GettingStartedCard status={gettingStarted} workoutHref={workoutHref} dict={dict} />
          </div>
        )}
        <div className="mt-6">
          <NutritionCard dict={dict} />
        </div>
        <div className="mt-6">
          <DashboardGrid widgets={widgets} initialLayout={dashboardLayout} dict={dict} />
        </div>
      </main>
    </>
  );
}
