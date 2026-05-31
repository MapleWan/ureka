import { defineStore } from "pinia";
import { ref, computed } from "vue";
import api, { registerAuthHooks } from "@/utils/api";
import type { User } from "@/types";

export const useAuthStore = defineStore("auth", () => {
  const user = ref<User | null>(loadUser());
  const accessToken = ref<string | null>(null);
  const isRefreshing = ref(false);
  let refreshPromise: Promise<string | null> | null = null;

  // Register API client hooks so it can access tokens
  registerAuthHooks(
    () => accessToken.value,
    () => refreshToken()
  );

  const isAuthenticated = computed(() => !!accessToken.value);

  function loadUser(): User | null {
    try {
      const stored = localStorage.getItem("ureka_user");
      return stored ? JSON.parse(stored) : null;
    } catch {
      return null;
    }
  }

  function saveUser(u: User | null) {
    user.value = u;
    if (u) {
      localStorage.setItem("ureka_user", JSON.stringify(u));
    } else {
      localStorage.removeItem("ureka_user");
    }
  }

  async function login(email: string, password: string) {
    const data = await api.post<{ access_token: string }>("/auth/login", { email, password });
    accessToken.value = data.access_token;
    await fetchUser();
  }

  async function register(username: string, email: string, password: string) {
    await api.post("/auth/register", { username, email, password });
    // Auto-login after register
    await login(email, password);
  }

  async function fetchUser() {
    const u = await api.get<User>("/users/me");
    saveUser(u);
  }

  async function refreshToken(): Promise<string | null> {
    // Deduplicate concurrent refresh calls
    if (isRefreshing.value && refreshPromise) {
      return refreshPromise;
    }
    isRefreshing.value = true;
    refreshPromise = (async () => {
      try {
        const resp = await fetch("/api/v1/auth/refresh", {
          method: "POST",
          credentials: "include",
        });
        if (!resp.ok) throw new Error("Refresh failed");
        const json = await resp.json();
        accessToken.value = json.data.access_token;
        return accessToken.value;
      } catch {
        accessToken.value = null;
        saveUser(null);
        return null;
      } finally {
        isRefreshing.value = false;
        refreshPromise = null;
      }
    })();
    return refreshPromise;
  }

  async function logout() {
    try {
      await api.delete("/auth/logout");
    } catch {
      // Ignore errors during logout
    }
    accessToken.value = null;
    saveUser(null);
  }

  // Try to restore session on app init
  async function initAuth() {
    const token = await refreshToken();
    if (token) {
      await fetchUser();
    }
  }

  return {
    user,
    accessToken,
    isAuthenticated,
    isRefreshing,
    login,
    register,
    logout,
    fetchUser,
    refreshToken,
    initAuth,
  };
});
