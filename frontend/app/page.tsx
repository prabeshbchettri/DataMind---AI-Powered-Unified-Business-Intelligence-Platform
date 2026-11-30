import {
  Database,
  ShieldCheck,
  Workflow,
  type LucideIcon,
} from "lucide-react";

import { HealthStatus } from "@/features/foundation/components/health-status";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";

type SummaryCard = {
  title: string;
  status: string;
  statusVariant: "success" | "warning" | "planned";
  description: string;
  details: string[];
  Icon: LucideIcon;
};

const summaryCards: SummaryCard[] = [
  {
    title: "API foundation",
    status: "Verified locally",
    statusVariant: "success",
    description:
      "Health checks, safe error envelopes, request IDs, tenant-aware authorization, and durable job records.",
    details: [
      "Signed bearer-token verification",
      "Workspace and member role enforcement",
      "Idempotent background job execution",
    ],
    Icon: Workflow,
  },
  {
    title: "Verification scope",
    status: "Partial",
    statusVariant: "warning",
    description:
      "Automated checks run against the API with SQLite isolation. Managed infrastructure is prepared but not executed here.",
    details: [
      "PostgreSQL and Redis integration requires Docker",
      "Hosted identity provider remains an open decision",
      "No data source connectors are enabled yet",
    ],
    Icon: ShieldCheck,
  },
  {
    title: "Next milestone",
    status: "Not implemented",
    statusVariant: "planned",
    description:
      "Phase 2 adds the data foundation: PostgreSQL and CSV ingestion, Parquet publication, profiling, and relationship review.",
    details: [
      "Source connection management",
      "Raw preservation and preparation",
      "Profiles and candidate relationships",
    ],
    Icon: Database,
  },
];

export default function OverviewPage() {
  return (
    <div className="space-y-10">
      <header className="flex flex-col gap-5 sm:flex-row sm:items-start sm:justify-between">
        <div className="max-w-2xl">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-bio-300">
            Phase 1 foundation
          </p>
          <h1 className="mt-2 font-display text-3xl font-semibold text-moon-50 sm:text-4xl">
            Analytics workspace
          </h1>
          <p className="mt-3 text-sm leading-6 text-moon-300">
            Nexus Analytics connects business data sources, prepares governed
            datasets, and answers questions with traceable results. This build
            contains the verified foundation only; connectors and
            natural-language analytics are not enabled yet.
          </p>
        </div>
        <HealthStatus />
      </header>

      <section aria-labelledby="foundation-status-heading" className="space-y-4">
        <h2 id="foundation-status-heading" className="sr-only">
          Foundation status
        </h2>
        <div className="grid gap-4 md:grid-cols-3">
          {summaryCards.map((card) => (
            <Card key={card.title} className="flex flex-col">
              <CardHeader>
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-2">
                    <card.Icon
                      size={18}
                      className="text-bio-300"
                      aria-hidden="true"
                    />
                    <CardTitle>{card.title}</CardTitle>
                  </div>
                  <Badge variant={card.statusVariant}>{card.status}</Badge>
                </div>
                <CardDescription>{card.description}</CardDescription>
              </CardHeader>
              <CardContent className="mt-auto pt-4">
                <ul className="space-y-2 text-sm text-moon-300">
                  {card.details.map((detail) => (
                    <li key={detail} className="flex gap-2">
                      <span
                        className="mt-2 h-1 w-1 shrink-0 rounded-full bg-bio-400"
                        aria-hidden="true"
                      />
                      <span>{detail}</span>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      <section aria-labelledby="data-workspace-heading" className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2
            id="data-workspace-heading"
            className="font-display text-lg font-semibold text-moon-50"
          >
            Data workspace
          </h2>
          <Badge variant="planned">Phase 2</Badge>
        </div>
        <EmptyState
          icon={Database}
          title="No data sources connected"
          description="Source onboarding arrives with Phase 2 ingestion. This workspace shows no sample or fabricated data, so every future result can be traced to a real source."
        >
          <p className="text-xs text-moon-400">
            Connection forms are not available in this build.
          </p>
        </EmptyState>
      </section>

      <section aria-labelledby="trust-heading" className="space-y-4">
        <h2
          id="trust-heading"
          className="font-display text-lg font-semibold text-moon-50"
        >
          Authentication and trust
        </h2>
        <Alert
          variant="info"
          title="Local token verification is active; browser sign-in is not"
        >
          The API authenticates signed bearer tokens and enforces tenant
          membership on every protected operation. A hosted identity provider
          remains an open product decision, and the browser sign-in flow is not
          part of this build. No credentials are stored in the browser.
        </Alert>
      </section>

      <footer className="border-t border-night-border pt-5">
        <p className="text-xs leading-5 text-moon-500">
          Foundation build. The status indicator reflects the public API health
          endpoint only. Planned modules are labeled and disabled until their
          documented acceptance criteria are verified.
        </p>
      </footer>
    </div>
  );
}
