// =============================================================================
// ureka — API Client
// =============================================================================

import type { ApiResponse } from "@/types";

const BASE_URL = "/api/v1";

let getAccessToken: (() => string | null) | null = null;
let onRefreshToken: (() => Promise<string | null>) | null = null;
let isRefreshing = false;
let refreshPromise: Promise<string | null> | null = null;

/** Register auth hooks called from stores/auth.ts */
export function registerAuthHooks(
  getToken: () => string | null,
  refresh: () => Promise<string | null>
) {
  getAccessToken = getToken;
  onRefreshToken = refresh;
}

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
  options: RequestInit = {},
  retry = true
): Promise<T> {
  const url = `${BASE_URL}${endpoint}`;

  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  const token = getAccessToken?.();
  if (token) {
    (headers as Record<string, string>)["Authorization"] = `Bearer ${token}`;
  }

  let response = await fetch(url, { ...options, headers, credentials: "include" });

  // Auto-refresh on 401
  if (response.status === 401 && retry && onRefreshToken) {
    const newToken = await refreshWithLock();
    if (newToken) {
      (headers as Record<string, string>)["Authorization"] = `Bearer ${newToken}`;
      response = await fetch(url, { ...options, headers, credentials: "include" });
    } else {
      // Refresh failed — redirect to login
      window.location.href = "/auth/login";
      throw new ApiError(401, "Session expired");
    }
  }

  const data: ApiResponse<T> = await response.json();

  if (!response.ok || data.code !== 0) {
    throw new ApiError(data.code || response.status, data.message || "Request failed");
  }

  return data.data as T;
}

async function refreshWithLock(): Promise<string | null> {
  if (isRefreshing && refreshPromise) return refreshPromise;
  isRefreshing = true;
  refreshPromise = onRefreshToken!();
  const result = await refreshPromise;
  isRefreshing = false;
  refreshPromise = null;
  return result;
}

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
  del<T>(endpoint: string): Promise<T> {
    return request<T>(endpoint, { method: "DELETE" });
  },
  /** 上传文件（multipart/form-data），不设置 Content-Type 让浏览器自动处理 */
  async upload<T>(endpoint: string, formData: FormData): Promise<T> {
    const url = `${BASE_URL}${endpoint}`;
    const headers: Record<string, string> = {};

    const token = getAccessToken?.();
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    let response = await fetch(url, {
      method: "POST",
      headers,
      body: formData,
      credentials: "include",
    });

    if (response.status === 401 && onRefreshToken) {
      const newToken = await refreshWithLock();
      if (newToken) {
        headers["Authorization"] = `Bearer ${newToken}`;
        response = await fetch(url, {
          method: "POST",
          headers,
          body: formData,
          credentials: "include",
        });
      } else {
        window.location.href = "/auth/login";
        throw new ApiError(401, "Session expired");
      }
    }

    const data: ApiResponse<T> = await response.json();

    if (!response.ok || data.code !== 0) {
      throw new ApiError(data.code || response.status, data.message || "Upload failed");
    }

    return data.data as T;
  },
  /** 获取 API 基础 URL（用于构建下载链接等） */
  getBaseUrl(): string {
    return "";
  },
};

export { ApiError };
export default api;
