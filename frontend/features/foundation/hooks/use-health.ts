"use client";

import { useQuery } from "@tanstack/react-query";

import { getHealth } from "@/services/api-client";

export function useHealth() {
  return useQuery({
    queryKey: ["health"],
    queryFn: getHealth,
    refetchInterval: 30_000,
    retry: 1,
    staleTime: 15_000,
  });
}
