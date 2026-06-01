<script setup lang="ts">
import { ref, computed } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import { useSearchStore } from "@/stores/search";
import BaseDropdown from "@/components/common/BaseDropdown.vue";
import { useTheme } from "@/composables/useTheme";
import { useResponsive } from "@/composables/useResponsive";

const emit = defineEmits<{
  (e: "toggle-sidebar"): void;
}>();

const router = useRouter();
const auth = useAuthStore();
const searchStore = useSearchStore();
const { currentTheme, resolvedTheme, toggleTheme } = useTheme();
const { isMobile } = useResponsive();

const headerQuery = ref("");

function onHeaderSearchFocus() {
  searchStore.openOverlay();
}

function onHeaderSearchKeydown(e: KeyboardEvent) {
  if (e.key === "Enter") {
    e.preventDefault();
    const q = headerQuery.value.trim();
    if (q) {
      router.push(`/search?q=${encodeURIComponent(q)}`);
    }
  }
}

// 主题图标映射
const themeIcon = computed(() => {
  if (currentTheme.value === "auto") return "🔄";
  return resolvedTheme.value === "dark" ? "🌙" : "☀️";
});

const themeTooltip = computed(() => {
  if (currentTheme.value === "auto") return "Auto (follow system)";
  return currentTheme.value === "dark" ? "Switch to auto" : "Switch to dark";
});

const userMenuItems = [
  { label: "Settings", action: () => router.push("/settings") },
  { label: "Sign out", action: () => auth.logout().then(() => router.push("/auth/login")) },
];
</script>

<template>
  <header class="header-base">
    <!-- Left: Breadcrumb / page context -->
    <div class="header-left">
      <!-- Hamburger (mobile only) -->
      <button v-if="isMobile" class="header-btn hamburger" @click="emit('toggle-sidebar')" aria-label="Toggle sidebar">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
          <line x1="3" y1="6" x2="21" y2="6" />
          <line x1="3" y1="12" x2="21" y2="12" />
          <line x1="3" y1="18" x2="21" y2="18" />
        </svg>
      </button>
      <span class="header-title">{{ $route.meta.title || "ureka" }}</span>
    </div>

    <!-- Right: Actions -->
    <div class="header-right">
      <!-- Global search -->
      <div class="search-box" :class="{ 'search-box--compact': isMobile }">
        <span class="search-icon" @click="isMobile ? searchStore.openOverlay() : undefined" :class="{ 'search-icon--btn': isMobile }">🔍</span>
        <input
          v-if="!isMobile"
          v-model="headerQuery"
          type="text"
          placeholder="搜索笔记... (Ctrl+K)"
          class="search-input"
          @focus="onHeaderSearchFocus"
          @keydown="onHeaderSearchKeydown"
        />
        <kbd v-if="!isMobile" class="search-kbd">⌘K</kbd>
      </div>

      <!-- Theme toggle (light → dark → auto → light) -->
      <button class="header-btn" @click="toggleTheme" :title="themeTooltip">
        {{ themeIcon }}
      </button>

      <!-- New Note -->
      <button class="btn-primary text-sm">
        + New
      </button>

      <!-- User menu -->
      <BaseDropdown v-if="auth.isAuthenticated" :items="userMenuItems">
        <template #trigger>
          <div class="user-avatar">
            {{ auth.user?.username?.charAt(0).toUpperCase() || "U" }}
          </div>
        </template>
      </BaseDropdown>
      <router-link v-else to="/auth/login" class="signin-link">Sign in</router-link>
    </div>
  </header>
</template>

<style scoped>
.header-base {
  height: var(--header-height);
  min-height: var(--header-height);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  border-bottom: 1px solid var(--header-border);
  background: var(--header-bg);
  z-index: 5;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-title {
  font-size: var(--fs-lg);
  font-weight: 600;
  letter-spacing: -0.01em;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.search-box {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: var(--bg-hover);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  min-width: 240px;
}

.search-box--compact {
  min-width: auto;
  padding: 6px;
}

.search-icon {
  font-size: 14px;
  opacity: 0.4;
}

.search-icon--btn {
  cursor: pointer;
  padding: 4px;
  opacity: 0.6;
}

.search-icon--btn:hover {
  opacity: 1;
}

.search-input {
  border: none;
  background: none;
  outline: none;
  flex: 1;
  font-size: var(--fs-base);
  color: var(--text-primary);
}

.search-input::placeholder {
  color: var(--text-muted);
}

.search-kbd {
  padding: 2px 6px;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-xs);
  font-size: 11px;
  color: var(--text-muted);
  font-family: var(--font-mono);
}

.header-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  transition: all var(--transition-fast);
  cursor: pointer;
  font-size: 16px;
}

.header-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-full);
  background: var(--accent);
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.user-avatar:hover {
  filter: brightness(1.1);
}

.signin-link {
  font-size: var(--fs-sm);
  font-weight: 500;
  color: var(--text-secondary);
  text-decoration: none;
  padding: 6px 12px;
  border-radius: var(--radius-sm);
  transition: all var(--transition-fast);
}

.signin-link:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
  text-decoration: none;
}

.btn-primary {
  background: var(--accent);
  color: var(--btn-primary-text);
  padding: 6px 14px;
  border-radius: var(--radius-sm);
  font-weight: 500;
  font-size: var(--fs-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn-primary:hover {
  filter: brightness(1.1);
}
</style>
