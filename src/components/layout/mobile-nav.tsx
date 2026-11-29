"use client";

import { useRef, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Menu } from "lucide-react";
import { getMobileNavItems } from "@/lib/nav";
import { getSpiritualNavItem } from "@/lib/personalization";
import { MobileMenu } from "@/components/layout/mobile-menu";
import type { ActivityMode } from "@/lib/activity";
import { cn } from "@/lib/utils";
import type { Dictionary } from "@/i18n/dictionaries/en";

export function MobileNav({
  dict,
  mode = null,
  isAdmin = false,
}: {
  dict: Dictionary;
  mode?: ActivityMode | null;
  isAdmin?: boolean;
}) {
  const pathname = usePathname();
  const [menuOpen, setMenuOpen] = useState(false);
  const menuButtonRef = useRef<HTMLButtonElement>(null);
  // Purpose slot always links to Spiritual (which contains the Bible).
  const items = getMobileNavItems(getSpiritualNavItem(), mode);

  return (
    <>
      <nav className="glass fixed inset-x-0 bottom-0 z-40 flex items-stretch justify-around border-t border-border pb-[env(safe-area-inset-bottom)] lg:hidden">
        {items.map((item) => {
          const active =
            pathname === item.href || pathname.startsWith(item.href + "/");
          return (
            <Link
              key={item.href}
              href={item.href}
              aria-current={active ? "page" : undefined}
              className={cn(
                "flex flex-1 flex-col items-center gap-1 py-2.5 text-xs font-medium transition-colors",
                active ? "text-accent-bright" : "text-faint",
              )}
            >
              <item.icon className="size-5" />
              {item.labelKey ? dict[item.labelKey] : item.label}
            </Link>
          );
        })}
        {/* Opens the full-screen menu with every section (the sidebar is hidden on mobile). */}
        <button
          ref={menuButtonRef}
          type="button"
          data-testid="mobile-more-button"
          onClick={() => setMenuOpen(true)}
          aria-haspopup="dialog"
          aria-expanded={menuOpen}
          className="flex flex-1 flex-col items-center gap-1 py-2.5 text-xs font-medium text-faint transition-colors hover:text-accent-bright"
        >
          <Menu className="size-5" />
          {dict["nav.more"]}
        </button>
      </nav>

      {menuOpen && (
        <MobileMenu
          dict={dict}
          mode={mode}
          isAdmin={isAdmin}
          onClose={() => setMenuOpen(false)}
          returnFocusRef={menuButtonRef}
        />
      )}
    </>
  );
}
