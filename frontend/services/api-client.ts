import { z } from "zod";

const FALLBACK_BASE_URL = "http://localhost:8000/api/v1";

function resolveBaseUrl(): string {
  const candidate = process.env.NEXT_PUBLIC_API_BASE_URL ?? FALLBACK_BASE_URL;
  try {
    return new URL(candidate).toString().replace(/\/+$/, "");
  } catch {
    return FALLBACK_BASE_URL;
  }
}

export const API_BASE_URL = resolveBaseUrl();

const errorEnvelopeSchema = z.object({
  error: z.object({
    code: z.string(),
    message: z.string(),
    request_id: z.string().optional(),
    retryable: z.boolean().optional(),
    details: z.unknown().optional(),
  }),
});

const healthSchema = z.object({
  status: z.literal("ok"),
});

export type HealthResponse = z.infer<typeof healthSchema>;

type ApiErrorOptions = {
  code: string;
  status: number;
  retryable: boolean;
  requestId?: string;
  details?: unknown;
};

export class ApiError extends Error {
  readonly code: string;
  readonly status: number;
  readonly retryable: boolean;
  readonly requestId?: string;
  readonly details?: unknown;

  constructor(message: string, options: ApiErrorOptions) {
    super(message);
    this.name = "ApiError";
    this.code = options.code;
    this.status = options.status;
    this.retryable = options.retryable;
    this.requestId = options.requestId;
    this.details = options.details;
  }
}

function buildHeaders(init: RequestInit, token?: string): Headers {
  const headers = new Headers(init.headers);
  if (!headers.has("Accept")) {
    headers.set("Accept", "application/json");
  }
  if (init.body !== undefined && !(init.body instanceof FormData)) {
    if (!headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  return headers;
}

async function requestUrl<T>(url: string, init: RequestInit, token?: string): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, {
      ...init,
      cache: "no-store",
      headers: buildHeaders(init, token),
    });
  } catch {
    throw new ApiError("The API could not be reached.", {
      code: "NETWORK_ERROR",
      status: 0,
      retryable: true,
    });
  }

  const rawBody = await response.text();
  let payload: unknown;
  if (rawBody.trim() !== "") {
    try {
      payload = JSON.parse(rawBody);
    } catch {
      payload = undefined;
    }
  }

  if (!response.ok) {
    const parsed = errorEnvelopeSchema.safeParse(payload);
    if (parsed.success) {
      throw new ApiError(parsed.data.error.message, {
        code: parsed.data.error.code,
        status: response.status,
        retryable: parsed.data.error.retryable ?? response.status >= 500,
        requestId: parsed.data.error.request_id,
        details: parsed.data.error.details,
      });
    }
    throw new ApiError("The API request failed.", {
      code: "INTERNAL_ERROR",
      status: response.status,
      retryable: response.status >= 500,
    });
  }

  if (payload === undefined) {
    throw new ApiError("The API returned an unreadable response.", {
      code: "INVALID_RESPONSE",
      status: response.status,
      retryable: false,
    });
  }

  return payload as T;
}

export type ApiRequestOptions = RequestInit & {
  token?: string;
};

export async function apiRequest<T>(path: string, options: ApiRequestOptions = {}): Promise<T> {
  const { token, ...init } = options;
  const url = new URL(path.replace(/^\/+/, ""), `${API_BASE_URL}/`).toString();
  return requestUrl<T>(url, init, token);
}

export async function getHealth(): Promise<HealthResponse> {
  const url = new URL("/health/live", `${API_BASE_URL}/`).toString();
  const payload = await requestUrl<unknown>(url, { method: "GET" });
  const parsed = healthSchema.safeParse(payload);
  if (!parsed.success) {
    throw new ApiError("The API health response was invalid.", {
      code: "INVALID_RESPONSE",
      status: 200,
      retryable: false,
    });
  }
  return parsed.data;
}
