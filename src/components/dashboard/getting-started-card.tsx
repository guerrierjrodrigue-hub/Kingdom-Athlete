import Link from "next/link";
import { Check, Circle } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { completedSteps, type GettingStartedStatus } from "@/lib/getting-started";
import type { Dictionary } from "@/i18n/dictionaries/en";

/**
 * "First steps" checklist shown at the top of the dashboard until the user has
 * done each of the three basics. Ticks itself from real activity.
 */
export function GettingStartedCard({
  status,
  workoutHref,
  dict,
}: {
  status: GettingStartedStatus;
  workoutHref: string;
  dict: Dictionary;
}) {
  const done = completedSteps(status);
  const steps = [
    { done: status.workout, label: dict["gettingStarted.workout"], href: workoutHref },
    { done: status.habit, label: dict["gettingStarted.habit"], href: "/habits" },
    { done: status.journal, label: dict["gettingStarted.journal"], href: "/journal" },
  ];

  return (
    <Card>
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 className="font-serif text-lg font-semibold">{dict["gettingStarted.title"]}</h2>
          <p className="mt-0.5 text-sm text-muted">{dict["gettingStarted.subtitle"]}</p>
        </div>
        <span className="shrink-0 text-xs font-semibold text-accent-bright">
          {done} {dict["gettingStarted.of"]} 3 {dict["gettingStarted.done"]}
        </span>
      </div>
      <div className="mt-3">
        <Progress value={done / 3} />
      </div>
      <ul className="mt-4 space-y-2">
        {steps.map((s) => (
          <li key={s.href}>
            <Link
              href={s.href}
              className="flex min-h-12 items-center gap-3 rounded-xl border border-border bg-surface-2 px-3.5 py-2.5 text-sm font-medium transition hover:border-accent/40"
            >
              {s.done ? (
                <Check className="size-5 shrink-0 text-accent-bright" />
              ) : (
                <Circle className="size-5 shrink-0 text-faint" />
              )}
              <span className={s.done ? "text-muted line-through" : ""}>{s.label}</span>
            </Link>
          </li>
        ))}
      </ul>
    </Card>
  );
}
