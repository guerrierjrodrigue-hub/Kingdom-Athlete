"use client";

import { useState } from "react";
import { ChevronDown, ChevronUp } from "lucide-react";
import { Button } from "@/components/ui/button";

/**
 * Keeps the full widget grid folded away for brand-new users so the first screen
 * stays simple. One tap reveals everything.
 */
export function CollapsibleDashboard({
  showLabel,
  hideLabel,
  children,
}: {
  showLabel: string;
  hideLabel: string;
  children: React.ReactNode;
}) {
  const [open, setOpen] = useState(false);
  return (
    <div>
      <Button variant="secondary" className="w-full" onClick={() => setOpen((v) => !v)} aria-expanded={open}>
        {open ? <ChevronUp className="size-4" /> : <ChevronDown className="size-4" />}
        {open ? hideLabel : showLabel}
      </Button>
      {open && <div className="mt-6">{children}</div>}
    </div>
  );
}
