import Link from "next/link";
import { Apple, ChevronRight } from "lucide-react";
import { Card } from "@/components/ui/card";
import type { Dictionary } from "@/i18n/dictionaries/en";

/**
 * Short quick-access card to the Nutrition section, shown on the dashboard for
 * every activity mode. Nutrition is otherwise easy to miss on mobile, so this
 * is a discoverable shortcut to meal tracking.
 */
export function NutritionCard({ dict }: { dict: Dictionary }) {
  return (
    <Link href="/nutrition" className="block">
      <Card className="flex items-center gap-4 transition hover:border-accent/40">
        <span className="inline-flex size-11 shrink-0 items-center justify-center rounded-xl bg-accent/10 text-accent-bright">
          <Apple className="size-5" />
        </span>
        <div className="min-w-0 flex-1">
          <p className="font-serif text-base font-semibold">{dict["dashboard.nutrition.title"]}</p>
          <p className="truncate text-sm text-muted">{dict["dashboard.nutrition.body"]}</p>
        </div>
        <ChevronRight className="size-5 shrink-0 text-faint" />
      </Card>
    </Link>
  );
}
