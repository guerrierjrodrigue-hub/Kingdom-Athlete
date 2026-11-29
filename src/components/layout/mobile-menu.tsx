"use client";

import { useEffect, useRef, type RefObject } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { X, ShieldCheck } from "lucide-react";
import {
  dashboardNavItem,
  getNavGroups,
  getStandaloneNavItems,
  type NavItem,
} from "@/lib/nav";
import { getPurposeNavItems } from "@/lib/personalization";
import type { ActivityMode } from "@/lib/activity";
import { cn } from "@/lib/utils";
import type { Dictionary } from "@/i18n/dictionaries/en";

function label(item: NavItem, dict: Dictionary): string {
  return item.labelKey ? dict[item.labelKey] : item.label;
}

/**
 * Full-screen navigation panel for mobile (the sidebar is hidden below `lg`).
 * It mirrors the sidebar: dashboard, the activity-aware pillar groups, and the
 * standalone items, all from getNavGroups so nothing can drift. Rendered only
 * while open. Closes on a link tap, the back button, Escape, the close button,
 * or a backdrop tap; focus is trapped and returned to the trigger on close.
 */
export function MobileMenu({
  dict,
  mode = null,
  isAdmin = false,
  onClose,
  returnFocusRef,
}: {
  dict: Dictionary;
  mode?: ActivityMode | null;
  isAdmin?: boolean;
  onClose: () => void;
  returnFocusRef?: RefObject<HTMLButtonElement | null>;
}) {
  const pathname = usePathname();
  const isActive = (href: string) => pathname === href || pathname.startsWith(href + "/");
  const groups = getNavGroups(getPurposeNavItems(), mode);
  const standalone = getStandaloneNavItems();

  const panelRef = useRef<HTMLDivElement>(null);
  const closeBtnRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    // A history entry so the hardware/browser back button closes the menu
    // instead of leaving the page.
    window.history.pushState({ kaMenu: true }, "");
    const onPop = () => onClose();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        window.history.back(); // pops our entry -> popstate -> onClose
        return;
      }
      if (e.key !== "Tab") return;
      const panel = panelRef.current;
      if (!panel) return;
      const focusable = panel.querySelectorAll<HTMLElement>("a[href], button:not([disabled])");
      if (focusable.length === 0) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    };

    window.addEventListener("popstate", onPop);
    document.addEventListener("keydown", onKey);
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    closeBtnRef.current?.focus();
    // The trigger is stable for the menu's lifetime; capture it for the cleanup.
    const triggerToRefocus = returnFocusRef?.current ?? null;

    return () => {
      window.removeEventListener("popstate", onPop);
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = prevOverflow;
      triggerToRefocus?.focus();
    };
  }, [onClose, returnFocusRef]);

  return (
    <div className="fixed inset-0 z-50 lg:hidden" role="dialog" aria-modal="true" aria-label={dict["nav.menuTitle"]}>
      <button
        type="button"
        aria-hidden="true"
        tabIndex={-1}
        onClick={() => window.history.back()}
        className="absolute inset-0 h-full w-full bg-black/60"
      />
      <div
        ref={panelRef}
        className="glass absolute inset-0 flex h-full flex-col overflow-y-auto overflow-x-hidden bg-surface/95 pb-[env(safe-area-inset-bottom)]"
      >
        <div className="sticky top-0 flex items-center justify-between border-b border-border bg-surface/80 px-4 py-3 backdrop-blur">
          <p className="font-serif text-lg font-semibold">{dict["nav.menuTitle"]}</p>
          <button
            ref={closeBtnRef}
            type="button"
            onClick={() => window.history.back()}
            aria-label={dict["nav.closeMenu"]}
            className="inline-flex size-11 items-center justify-center rounded-lg text-muted transition hover:text-foreground"
          >
            <X className="size-5" />
          </button>
        </div>

        <nav className="flex flex-1 flex-col gap-1 px-4 py-4">
          <MenuLink item={dashboardNavItem} active={isActive(dashboardNavItem.href)} dict={dict} onClose={onClose} />

          {groups.map((group) => (
            <div key={group.id} className="mt-4 first:mt-0">
              <p className="px-3 text-xs font-semibold uppercase tracking-wide text-faint">
                {group.labelKey ? dict[group.labelKey] : group.label}
              </p>
              <div className="mt-1 flex flex-col gap-1">
                {group.items.map((item) => (
                  <MenuLink key={item.href} item={item} active={isActive(item.href)} dict={dict} onClose={onClose} />
                ))}
              </div>
            </div>
          ))}

          <div className="mt-4 flex flex-col gap-1 border-t border-border pt-4">
            {standalone.map((item) => (
              <MenuLink key={item.href} item={item} active={isActive(item.href)} dict={dict} onClose={onClose} />
            ))}
            {isAdmin && (
              <Link
                href="/admin"
                onClick={onClose}
                aria-current={isActive("/admin") ? "page" : undefined}
                className="flex min-h-11 items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-muted transition-colors hover:bg-surface-2/60 hover:text-foreground"
              >
                <ShieldCheck className="size-5 text-faint" />
                {dict["nav.admin"]}
              </Link>
            )}
          </div>
        </nav>
      </div>
    </div>
  );
}

function MenuLink({
  item,
  active,
  dict,
  onClose,
}: {
  item: NavItem;
  active: boolean;
  dict: Dictionary;
  onClose: () => void;
}) {
  return (
    <Link
      href={item.href}
      onClick={onClose}
      aria-current={active ? "page" : undefined}
      className={cn(
        "flex min-h-11 items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors",
        active ? "bg-surface-2 text-foreground" : "text-muted hover:bg-surface-2/60 hover:text-foreground",
      )}
    >
      <item.icon className={cn("size-5", active ? "text-accent-bright" : "text-faint")} />
      {label(item, dict)}
    </Link>
  );
}
