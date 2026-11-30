"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  ChartNoAxesCombined,
  Database,
  LayoutDashboard,
  MessageSquare,
  Network,
  Settings,
  Table2,
  type LucideIcon,
} from "lucide-react";

import { HealthStatus } from "@/features/foundation/components/health-status";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/cn";

type EnabledNavItem = {
  href: string;
  label: string;
  icon: LucideIcon;
};

type PlannedNavItem = {
  label: string;
  icon: LucideIcon;
  phase: string;
};

const enabledNavigation: EnabledNavItem[] = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
];

const plannedNavigation: PlannedNavItem[] = [
  { label: "Data sources", icon: Database, phase: "Phase 2" },
  { label: "Datasets", icon: Table2, phase: "Phase 2" },
  { label: "Semantic studio", icon: Network, phase: "Phase 2" },
  { label: "AI analytics", icon: MessageSquare, phase: "Phase 4" },
  { label: "Administration", icon: Settings, phase: "Phase 3" },
];

function currentTitle(pathname: string): string {
  return (
    enabledNavigation.find((item) => item.href === pathname)?.label ?? "Overview"
  );
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const title = currentTitle(pathname);

  return (
    <div className="min-h-screen bg-night-950">
      <a
        href="#main-content"
        className="sr-only z-50 rounded-lg bg-bio-600 px-4 py-2 text-sm font-medium text-moon-50 focus:not-sr-only focus:fixed focus:left-4 focus:top-4"
      >
        Skip to content
      </a>

      <aside className="fixed inset-y-0 left-0 z-30 hidden w-[260px] flex-col border-r border-night-border bg-night-900 px-4 py-6 lg:flex">
        <Link
          href="/"
          className="flex items-center gap-3 rounded-lg px-2 py-1 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bio-300"
        >
          <span
            className="flex h-9 w-9 items-center justify-center rounded-xl border border-bio-500/30 bg-bio-500/10 text-bio-300"
            aria-hidden="true"
          >
            <ChartNoAxesCombined size={18} />
          </span>
          <span className="min-w-0">
            <span className="block truncate font-display text-[15px] font-semibold text-moon-50">
              Nexus Analytics
            </span>
            <span className="block text-xs text-moon-400">Foundation build</span>
          </span>
        </Link>

        <nav aria-label="Primary" className="mt-8 flex-1">
          <ul className="space-y-1">
            {enabledNavigation.map((item) => {
              const isActive = pathname === item.href;
              return (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    aria-current={isActive ? "page" : undefined}
                    className={cn(
                      "flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors duration-150 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bio-300",
                      isActive
                        ? "bg-night-800 text-moon-50"
                        : "text-moon-300 hover:bg-night-850 hover:text-moon-100",
                    )}
                  >
                    <item.icon size={18} aria-hidden="true" />
                    {item.label}
                  </Link>
                </li>
              );
            })}
          </ul>

          <p
            id="planned-navigation"
            className="mt-8 px-3 text-xs font-semibold uppercase tracking-[0.14em] text-moon-500"
          >
            Planned
          </p>
          <ul aria-labelledby="planned-navigation" className="mt-2 space-y-1">
            {plannedNavigation.map((item) => (
              <li
                key={item.label}
                className="flex items-center justify-between gap-2 rounded-lg px-3 py-2 text-sm text-moon-400"
                title={`${item.label} is planned for ${item.phase}`}
              >
                <span className="flex min-w-0 items-center gap-3">
                  <item.icon size={18} aria-hidden="true" className="shrink-0" />
                  <span className="truncate">{item.label}</span>
                </span>
                <Badge variant="planned">{item.phase}</Badge>
              </li>
            ))}
          </ul>
        </nav>

        <div className="mt-6 rounded-xl border border-night-border bg-night-850 p-4">
          <div className="flex items-center justify-between gap-2">
            <p className="text-xs font-semibold text-moon-200">Phase 1</p>
            <Badge variant="accent">Active</Badge>
          </div>
          <p className="mt-2 text-xs leading-5 text-moon-400">
            Foundation setup in progress. Only verified surfaces are enabled.
          </p>
        </div>
      </aside>

      <div className="lg:pl-[260px]">
        <header className="sticky top-0 z-20 border-b border-night-border bg-night-950/95 backdrop-blur">
          <div className="flex h-16 items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
            <div className="flex min-w-0 items-center gap-3">
              <Link
                href="/"
                className="flex items-center gap-2 rounded-lg px-1 py-1 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bio-300 lg:hidden"
              >
                <ChartNoAxesCombined
                  size={18}
                  className="text-bio-300"
                  aria-hidden="true"
                />
                <span className="font-display text-sm font-semibold text-moon-50">
                  Nexus Analytics
                </span>
              </Link>
              <div className="hidden sm:block">
                <p className="font-display text-sm font-semibold text-moon-50">
                  {title}
                </p>
                <p className="text-xs text-moon-400">
                  Multi-source analytics platform
                </p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <Badge variant="neutral">Foundation</Badge>
              <HealthStatus />
            </div>
          </div>
        </header>

        <main
          id="main-content"
          className="mx-auto w-full max-w-6xl px-4 py-8 sm:px-6 lg:px-8 lg:py-10"
        >
          {children}
        </main>
      </div>
    </div>
  );
}
