// =============================================================================
// ureka — API Client
// =============================================================================

import type { ApiResponse } from "@/types";

const BASE_URL = "/api/v1";

class ApiError extends Error {
  code: number;

  constructor(code: number, message: string) {
    super(message);
    this.code = code;
    this.name = "ApiError";
  }
}

async function request<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${BASE_URL}${endpoint}`;

  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  // Attach auth token if available (Phase 2+)
  const token = localStorage.getItem("access_token");
  if (token) {
    (headers as Record<string, string>)["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  // Handle 401 — token refresh (Phase 2+)
  // TODO: Implement automatic token refresh in Phase 2

  const data: ApiResponse<T> = await response.json();

  if (!response.ok || data.code !== 0) {
    throw new ApiError(data.code || response.status, data.message || "Request failed");
  }

  return data.data as T;
}

// ── HTTP method helpers ────────────────────────────────────────────────────

export const api = {
  get<T>(endpoint: string, params?: Record<string, string>): Promise<T> {
    const searchParams = params ? `?${new URLSearchParams(params)}` : "";
    return request<T>(`${endpoint}${searchParams}`);
  },

  post<T>(endpoint: string, body?: unknown): Promise<T> {
    return request<T>(endpoint, {
      method: "POST",
      body: body ? JSON.stringify(body) : undefined,
    });
  },

  put<T>(endpoint: string, body?: unknown): Promise<T> {
    return request<T>(endpoint, {
      method: "PUT",
      body: body ? JSON.stringify(body) : undefined,
    });
  },

  delete<T>(endpoint: string): Promise<T> {
    return request<T>(endpoint, { method: "DELETE" });
  },
};

export { ApiError };
export default api;
