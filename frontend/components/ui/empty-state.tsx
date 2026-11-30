import type { ReactNode } from "react";
import type { LucideIcon } from "lucide-react";

import { cn } from "@/lib/cn";

export type EmptyStateProps = {
  icon: LucideIcon;
  title: string;
  description: string;
  children?: ReactNode;
  className?: string;
};

export function EmptyState({
  icon: Icon,
  title,
  description,
  children,
  className,
}: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center rounded-2xl border border-dashed border-night-border bg-night-900/60 px-6 py-10 text-center",
        className,
      )}
    >
      <div
        className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl border border-bio-500/30 bg-bio-500/10 text-bio-300"
        aria-hidden="true"
      >
        <Icon size={20} />
      </div>
      <h3 className="font-display text-base font-semibold text-moon-50">
        {title}
      </h3>
      <p className="mt-2 max-w-md text-sm leading-6 text-moon-400">
        {description}
      </p>
      {children ? <div className="mt-4">{children}</div> : null}
    </div>
  );
}
