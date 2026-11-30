import { afterEach, describe, expect, it, vi } from "vitest";

import {
  ApiError,
  apiRequest,
  getHealth,
} from "@/services/api-client";

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("apiRequest", () => {
  it("joins the versioned API base path", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValue(jsonResponse({ items: [] }));
    vi.stubGlobal("fetch", fetchMock);

    const result = await apiRequest<{ items: unknown[] }>("/workspaces");

    expect(result).toEqual({ items: [] });
    const [url] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe("http://localhost:8000/api/v1/workspaces");
  });

  it("sends bearer tokens when provided", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ ok: true }));
    vi.stubGlobal("fetch", fetchMock);

    await apiRequest("/workspaces", { token: "test-token" });

    const [, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    const headers = new Headers(init.headers);
    expect(headers.get("Authorization")).toBe("Bearer test-token");
  });

  it("maps API error envelopes to ApiError", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        jsonResponse(
          {
            error: {
              code: "RESOURCE_NOT_FOUND",
              message: "Workspace was not found.",
              request_id: "req-1",
              retryable: false,
            },
          },
          404,
        ),
      ),
    );

    const failure = apiRequest("/workspaces/missing");
    await expect(failure).rejects.toBeInstanceOf(ApiError);
    await expect(failure).rejects.toMatchObject({
      code: "RESOURCE_NOT_FOUND",
      status: 404,
      retryable: false,
      requestId: "req-1",
    });
  });

  it("falls back to a safe error for non-JSON failures", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(new Response("<html>bad gateway</html>", { status: 502 })),
    );

    await expect(apiRequest("/workspaces")).rejects.toMatchObject({
      code: "INTERNAL_ERROR",
      status: 502,
      retryable: true,
    });
  });

  it("reports network failures as retryable", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("fetch failed")));

    await expect(apiRequest("/workspaces")).rejects.toMatchObject({
      code: "NETWORK_ERROR",
      status: 0,
      retryable: true,
    });
  });
});

describe("getHealth", () => {
  it("reads the public health endpoint at the API origin", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ status: "ok" }));
    vi.stubGlobal("fetch", fetchMock);

    await expect(getHealth()).resolves.toEqual({ status: "ok" });
    const [url] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe("http://localhost:8000/health/live");
  });

  it("rejects invalid health payloads", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(jsonResponse({ status: "unknown" })),
    );

    await expect(getHealth()).rejects.toMatchObject({
      code: "INVALID_RESPONSE",
      retryable: false,
    });
  });
});
