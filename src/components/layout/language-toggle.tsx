"use client";

import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { LOCALES, type LocaleCode } from "@/i18n/locales";
import { setLocale } from "@/app/actions/locale";
import { cn } from "@/lib/utils";

/**
 * Compact FR / EN switch for the app top bar, so the display language can be
 * changed from any page (it used to live only on the Profile page).
 */
export function LanguageToggle({
  currentLocale,
  ariaLabel,
}: {
  currentLocale: LocaleCode;
  ariaLabel: string;
}) {
  const router = useRouter();
  const [active, setActive] = useState<LocaleCode>(currentLocale);
  const [pending, startTransition] = useTransition();

  function choose(code: LocaleCode) {
    if (code === active) return;
    setActive(code);
    startTransition(async () => {
      await setLocale(code);
      router.refresh();
    });
  }

  return (
    <div
      role="group"
      aria-label={ariaLabel}
      className="inline-flex items-center rounded-full border border-border bg-surface-2 p-0.5"
    >
      {LOCALES.map((l) => (
        <button
          key={l.code}
          type="button"
          disabled={pending}
          onClick={() => choose(l.code)}
          aria-pressed={active === l.code}
          aria-label={l.nativeLabel}
          className={cn(
            "rounded-full px-2.5 py-1 text-xs font-semibold uppercase transition disabled:opacity-60",
            active === l.code
              ? "bg-accent/20 text-accent-bright"
              : "text-muted hover:text-foreground",
          )}
        >
          {l.code}
        </button>
      ))}
    </div>
  );
}
