const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: "include",
    ...init,
    headers: {
      "Accept": "application/json",
      ...(init.headers ?? {}),
    },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new ApiError(payload?.error?.message ?? payload?.detail ?? "Request failed", response.status);
  }
  return payload.data as T;
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown, csrf?: string) =>
    request<T>(path, {
      method: "POST",
      headers: {
        ...(body instanceof FormData
          ? { "Idempotency-Key": crypto.randomUUID() }
          : { "Content-Type": "application/json" }),
        ...(csrf ? { "X-CSRF-Token": csrf } : {}),
      },
      body: body instanceof FormData ? body : JSON.stringify(body),
    }),
  put: <T>(path: string, body: unknown, csrf?: string) =>
    request<T>(path, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        ...(csrf ? { "X-CSRF-Token": csrf } : {}),
      },
      body: JSON.stringify(body),
    }),
  delete: <T>(path: string, csrf?: string) =>
    request<T>(path, {
      method: "DELETE",
      headers: csrf ? { "X-CSRF-Token": csrf } : {},
    }),
};

export function csrfCookie(): string | undefined {
  if (typeof document === "undefined") return undefined;
  return document.cookie
    .split("; ")
    .find((part) => part.startsWith("nrag1_csrf="))
    ?.split("=")[1];
}
