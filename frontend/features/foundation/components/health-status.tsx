"use client";

import { CircleAlert, CircleCheck, Loader2 } from "lucide-react";

import { useHealth } from "@/features/foundation/hooks/use-health";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

export function HealthStatus() {
  const { data, isPending, isError, isFetching, refetch } = useHealth();

  return (
    <div className="flex flex-wrap items-center gap-2" aria-live="polite">
      {isPending ? (
        <Badge variant="neutral">
          <Loader2
            size={12}
            className="motion-safe:animate-spin"
            aria-hidden="true"
          />
          Checking API
        </Badge>
      ) : null}

      {isError ? (
        <>
          <Badge variant="danger">
            <CircleAlert size={12} aria-hidden="true" />
            API offline
          </Badge>
          <Button
            variant="tertiary"
            size="sm"
            onClick={() => void refetch()}
            isLoading={isFetching}
          >
            Retry
          </Button>
        </>
      ) : null}

      {data ? (
        <Badge variant="success">
          <CircleCheck size={12} aria-hidden="true" />
          API online
        </Badge>
      ) : null}
    </div>
  );
}
