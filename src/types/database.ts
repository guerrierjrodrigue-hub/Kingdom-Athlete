/**
 * Minimal, hand-written Database type for Supabase clients.
 * Covers the tables the app reads/writes today. Once a Supabase project exists,
 * replace this file with the output of:
 *   supabase gen types typescript --local > src/types/database.ts
 */

type Timestamptz = string;
type DateStr = string;

/** A table whose Insert/Update are derived loosely from its Row. */
interface T<Row> {
  Row: Row;
  Insert: Partial<Row>;
  Update: Partial<Row>;
  Relationships: [];
}

export interface XpEventRow {
  id: string;
  user_id: string;
  type: string;
  ref_id: string;
  day: DateStr;
  xp: number;
  created_at: Timestamptz;
}

export interface ProfileRow {
  id: string;
  name: string;
  email: string | null;
  avatar_url: string | null;
  bio: string | null;
  church: string | null;
  favorite_verse: string | null;
  level: "beginner" | "intermediate" | "advanced";
  height_cm: number | null;
  weight_kg: number | null;
  goal: string | null;
  gender: string | null;
  birth_date: DateStr | null;
  equipment: string | null;
  training_days: number | null;
  reminder_time: string | null;
  is_premium: boolean;
  is_admin: boolean;
  show_on_leaderboard: boolean;
  xp: number;
  streak: number;
  primary_goal: string | null;
  primary_goals: string[];
  identities: string[];
  onboarded_at: Timestamptz | null;
  joined_at: Timestamptz;
  updated_at: Timestamptz;
  welcome_email_sent_at: Timestamptz | null;
  timezone: string;
  /** Runner mode: "strength" | "running" | "both" (null until onboarded). */
  primary_activity: "strength" | "running" | "both" | null;
  /** Runner onboarding: experience level (null until the 2 questions are answered). */
  run_level: "new" | "5k" | "10k" | null;
  /** Runner onboarding: chosen objective (null until answered). "free" = no plan. */
  run_goal_kind: "5k" | "10k" | "half" | "free" | null;
  // Billing (Stripe). Written only by the service role / the checkout + webhook
  // routes; the `authenticated` role has no UPDATE privilege on these (0040).
  stripe_customer_id: string | null;
  stripe_subscription_id: string | null;
  subscription_price_id: string | null;
  subscription_status: string | null;
  current_period_end: Timestamptz | null;
}

/** One logged run (owner-only). pace_s_per_km is DB-generated. */
export interface RunRow {
  id: string;
  user_id: string;
  ran_on: DateStr;
  distance_m: number;
  duration_s: number;
  pace_s_per_km: number;
  kind: "easy" | "tempo" | "intervals" | "long" | "race";
  effort: number | null;
  note: string | null;
  source: "manual" | "chrono" | "import";
  plan_session_id: string | null;
  /** Optional shoe pair this run counts toward (null if removed or none). */
  shoe_id: string | null;
  created_at: Timestamptz;
}

/** A pair of running shoes with cumulative distance (owner-only). */
export interface RunShoeRow {
  id: string;
  user_id: string;
  name: string;
  distance_m: number;
  retired: boolean;
  created_at: Timestamptz;
}

/** One segment of a plan session. */
export interface RunSegment {
  kind: "warmup" | "run" | "walk" | "cooldown";
  seconds: number;
}

/** Per-week verse + prayer carried on a run plan (fr/en). */
export interface RunWeekMeta {
  week: number;
  verse_ref: string;
  verse_text: string;
  verse_ref_en: string;
  verse_text_en: string;
  prayer: string;
  prayer_en: string;
}

export interface RunPlanRow {
  id: string;
  slug: string;
  title: string;
  title_fr: string | null;
  description: string | null;
  description_fr: string | null;
  weeks: number;
  goal_distance_m: number | null;
  weeks_meta: RunWeekMeta[];
  sort_order: number;
  created_at: Timestamptz;
}

export interface RunPlanSessionRow {
  id: string;
  plan_id: string;
  week: number;
  day_in_week: number;
  title: string;
  title_fr: string | null;
  instructions: string | null;
  instructions_fr: string | null;
  segments: RunSegment[];
  sort_order: number;
  created_at: Timestamptz;
}

export interface RunGoalRow {
  id: string;
  user_id: string;
  target_distance_m: number;
  race_date: DateStr | null;
  target_time_s: number | null;
  created_at: Timestamptz;
  updated_at: Timestamptz;
}

export interface ProgramRow {
  id: string;
  slug: string;
  title: string;
  title_fr: string | null;
  description: string;
  description_fr: string | null;
  category:
    | "strength"
    | "fat-loss"
    | "running"
    | "walking"
    | "mobility"
    | "hiit"
    | "bodyweight";
  level: "beginner" | "intermediate" | "advanced";
  weeks: number;
  days_per_week: number;
  duration_minutes: number;
  cover_color: string;
  premium: boolean;
  created_at: Timestamptz;
}

export interface ExerciseRow {
  id: string;
  workout_day_id: string;
  exercise_order: number;
  name: string;
  name_fr: string | null;
  muscles: string[];
  sets: number;
  reps: string;
  rest_seconds: number;
  notes: string | null;
  video_url: string | null;
  instructions: string[];
  instructions_fr: string[] | null;
  image_url: string | null;
}

export interface WorkoutDayRow {
  id: string;
  program_week_id: string;
  day_order: number;
  title: string;
  title_fr: string | null;
  focus: string;
  focus_fr: string | null;
  duration_minutes: number;
}

export interface ProgramWeekRow {
  id: string;
  program_id: string;
  week_number: number;
}

export interface VerseRow {
  id: string;
  reference: string;
  text: string;
  translation: string;
}

export interface DevotionalRow {
  id: string;
  devotional_date: DateStr;
  quote: string;
  verse_id: string | null;
  prayer: string;
  reflection: string;
}

export interface BadgeRow {
  id: string;
  slug: string;
  name: string;
  name_fr: string | null;
  description: string;
  description_fr: string | null;
  icon: string;
}

export interface ReadingPlanRow {
  id: string;
  slug: string;
  title: string;
  description: string;
  total_days: number;
}

export type RecipeCategory = "weight-loss" | "muscle-gain" | "fasting" | "breakfast" | "quick-easy";

export interface RecipeRow {
  id: string;
  name: string;
  name_fr: string | null;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  minutes: number;
  tags: string[];
  category: RecipeCategory | null;
  ingredients: string[] | null;
  ingredients_fr: string[] | null;
  steps: string[] | null;
  steps_fr: string[] | null;
  image_url: string | null;
  /** Allergen codes present in the dish (gluten, peanuts, tree_nuts, fish, shellfish, dairy, eggs, soy, sesame). */
  allergens: string[];
  /** Number of servings the macros below are stated per. */
  servings: number;
  /** True only once a human has confirmed the allergen list; false by default. */
  allergens_verified: boolean;
}

export interface PrayerRequestRow {
  id: string;
  user_id: string;
  title: string;
  body: string;
  answered: boolean;
  created_at: Timestamptz;
}

export interface MemoryVerseRow {
  id: string;
  user_id: string;
  reference: string;
  text: string;
  mastery: number;
  created_at: Timestamptz;
}

export interface BibleMarkRow {
  id: string;
  user_id: string;
  translation: string;
  book: string;
  chapter: number;
  verse: number;
  kind: "bookmark" | "highlight";
  color: string | null;
  created_at: Timestamptz;
}

export interface CommunityPostRow {
  id: string;
  user_id: string;
  content: string;
  kind: "testimony" | "progress" | "prayer";
  created_at: Timestamptz;
  hidden: boolean;
}

export interface PostLikeRow {
  post_id: string;
  user_id: string;
}

export interface PostCommentRow {
  id: string;
  post_id: string;
  user_id: string;
  body: string;
  created_at: Timestamptz;
  hidden: boolean;
}

export interface ContentReportRow {
  id: string;
  reporter_id: string;
  post_id: string | null;
  comment_id: string | null;
  reason: string;
  status: "open" | "resolved";
  created_at: Timestamptz;
}

export interface UserBlockRow {
  blocker_id: string;
  blocked_id: string;
  created_at: Timestamptz;
}

export interface HabitRow {
  id: string;
  user_id: string;
  label: string;
  icon: string;
  created_at: Timestamptz;
}

export interface HabitLogRow {
  id: string;
  habit_id: string;
  user_id: string;
  log_date: DateStr;
  done: boolean;
}

export interface DailyStatRow {
  user_id: string;
  stat_date: DateStr;
  calories_burned: number;
  calories_goal: number;
  active_minutes: number;
  active_minutes_goal: number;
  protein_g: number;
  water_ml: number;
  water_goal_ml: number;
}

export interface UserBadgeRow {
  user_id: string;
  badge_id: string;
  earned_at: Timestamptz;
}

export interface ChallengeRow {
  id: string;
  title: string;
  title_fr: string | null;
  description: string;
  description_fr: string | null;
  type: "personal" | "friends" | "church";
  ends_at: DateStr | null;
  created_at: Timestamptz;
  created_by: string | null;
  duration_days: number;
  metric: string;
  start_date: DateStr | null;
  invite_code: string | null;
}

export interface ChallengeParticipantRow {
  challenge_id: string;
  user_id: string;
  progress: number;
  points: number;
  joined_at: Timestamptz;
}

export interface FoodLogRow {
  id: string;
  user_id: string;
  log_date: DateStr;
  name: string;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  created_at: Timestamptz;
}

export interface WorkoutLogRow {
  id: string;
  user_id: string;
  workout_day_id: string | null;
  duration_minutes: number;
  completed_at: Timestamptz;
  /** Generated (stored) UTC calendar date of completed_at; one log per day. */
  log_date: DateStr;
}

export interface UserPreferencesRow {
  user_id: string;
  dashboard_layout: { id: string; hidden: boolean }[];
  updated_at: Timestamptz;
}

export interface JournalEntryRow {
  id: string;
  user_id: string;
  title: string;
  body: string;
  created_at: Timestamptz;
}

export interface PushSubscriptionRow {
  id: string;
  user_id: string;
  endpoint: string;
  p256dh: string;
  auth: string;
  created_at: Timestamptz;
}

export interface NotificationPreferencesRow {
  user_id: string;
  locale: string;
  timezone: string;
  verse_reminder_enabled: boolean;
  verse_reminder_time: string | null;
  workout_reminder_enabled: boolean;
  workout_reminder_time: string | null;
  last_verse_sent_date: DateStr | null;
  last_workout_sent_date: DateStr | null;
  updated_at: Timestamptz;
}

export interface FeedbackRow {
  id: string;
  user_id: string;
  kind: "bug" | "idee" | "autre";
  message: string;
  page: string | null;
  user_agent: string | null;
  created_at: Timestamptz;
}

export interface Database {
  public: {
    Tables: {
      profiles: T<ProfileRow>;
      programs: T<ProgramRow>;
      program_weeks: T<ProgramWeekRow>;
      workout_days: T<WorkoutDayRow>;
      exercises: T<ExerciseRow>;
      verses: T<VerseRow>;
      devotionals: T<DevotionalRow>;
      badges: T<BadgeRow>;
      reading_plans: T<ReadingPlanRow>;
      recipes: T<RecipeRow>;
      prayer_requests: T<PrayerRequestRow>;
      memory_verses: T<MemoryVerseRow>;
      bible_marks: T<BibleMarkRow>;
      community_posts: T<CommunityPostRow>;
      post_likes: T<PostLikeRow>;
      post_comments: T<PostCommentRow>;
      content_reports: T<ContentReportRow>;
      user_blocks: T<UserBlockRow>;
      habits: T<HabitRow>;
      habit_logs: T<HabitLogRow>;
      daily_stats: T<DailyStatRow>;
      user_badges: T<UserBadgeRow>;
      challenges: T<ChallengeRow>;
      challenge_participants: T<ChallengeParticipantRow>;
      workout_logs: T<WorkoutLogRow>;
      food_logs: T<FoodLogRow>;
      user_preferences: T<UserPreferencesRow>;
      journal_entries: T<JournalEntryRow>;
      push_subscriptions: T<PushSubscriptionRow>;
      notification_preferences: T<NotificationPreferencesRow>;
      xp_events: T<XpEventRow>;
      runs: T<RunRow>;
      run_plans: T<RunPlanRow>;
      run_plan_sessions: T<RunPlanSessionRow>;
      run_goals: T<RunGoalRow>;
      run_shoes: T<RunShoeRow>;
      feedback: T<FeedbackRow>;
    };
    Views: Record<string, never>;
    Functions: {
      /** Recompute and store the caller's global streak; returns the fresh value. */
      ka_refresh_streak: {
        Args: Record<string, never>;
        Returns: number;
      };
    };
    Enums: {
      fitness_level: "beginner" | "intermediate" | "advanced";
      program_category:
        | "strength"
        | "fat-loss"
        | "running"
        | "walking"
        | "mobility"
        | "hiit"
        | "bodyweight";
      challenge_type: "personal" | "friends" | "church";
      post_kind: "testimony" | "progress" | "prayer";
    };
  };
}
