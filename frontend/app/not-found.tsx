import Link from "next/link";
import { Compass } from "lucide-react";

import { EmptyState } from "@/components/ui/empty-state";

export default function NotFound() {
  return (
    <div className="space-y-6 py-10">
      <EmptyState
        icon={Compass}
        title="Page not found"
        description="The page you requested does not exist or is not available in this foundation build."
      >
        <Link
          href="/"
          className="inline-flex h-11 items-center justify-center rounded-lg border border-night-border bg-night-850 px-4 text-sm font-medium text-moon-100 transition-colors duration-150 hover:bg-night-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bio-300"
        >
          Return to overview
        </Link>
      </EmptyState>
    </div>
  );
}
