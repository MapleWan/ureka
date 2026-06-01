<script setup lang="ts">
import { ref, computed } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import { useSearchStore } from "@/stores/search";
import BaseDropdown from "@/components/common/BaseDropdown.vue";
import { useTheme } from "@/composables/useTheme";
import { useLanguage } from "@/composables/useLanguage";

const emit = defineEmits<{
  (e: "toggle-sidebar"): void;
}>();

const router = useRouter();
const auth = useAuthStore();
const searchStore = useSearchStore();
const { t } = useLanguage();
const { currentTheme, resolvedTheme, toggleTheme } = useTheme();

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
  if (currentTheme.value === "auto") return t("header.themeAuto");
  return currentTheme.value === "dark" ? t("header.themeSwitchToAuto") : t("header.themeSwitchToDark");
});

const userMenuItems = computed(() => [
  { label: t("settings.title"), action: () => router.push("/settings") },
  { label: t("auth.logout"), action: () => auth.logout().then(() => router.push("/auth/login")) },
]);
</script>

<template>
  <header class="header-base">
    <!-- Left: Breadcrumb / page context -->
    <div class="header-left">
      <!-- Hamburger（CSS 响应式控制显示，无需 v-if） -->
      <button class="btn-icon sm:hidden" @click="emit('toggle-sidebar')" aria-label="Toggle sidebar">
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
      <div class="search-box sm:min-w-240px">
        <span class="search-icon sm:cursor-default cursor-pointer" @click="searchStore.openOverlay()">🔍</span>
        <input
          v-model="headerQuery"
          type="text"
          :placeholder="t('header.searchPlaceholder')"
          class="search-input hidden sm:block"
          @focus="onHeaderSearchFocus"
          @keydown="onHeaderSearchKeydown"
        />
        <kbd class="search-kbd hidden sm:inline-flex">⌘K</kbd>
      </div>

      <!-- Theme toggle（使用 btn-icon shortcut） -->
      <button class="btn-icon" @click="toggleTheme" :title="themeTooltip">
        {{ themeIcon }}
      </button>

      <!-- New Note（暂时隐藏）
      <button class="btn-primary text-sm" @click="router.push('/notes/new')">
        {{ t('header.newNote') }}
      </button>
      -->
      <!-- User menu -->
      <BaseDropdown v-if="auth.isAuthenticated" :items="userMenuItems">
        <template #trigger>
          <div class="user-avatar">
            {{ auth.user?.username?.charAt(0).toUpperCase() || "U" }}
          </div>
        </template>
      </BaseDropdown>
      <router-link v-else to="/auth/login" class="signin-link">{{ t('header.signIn') }}</router-link>
    </div>
  </header>
</template>

<style scoped>
/* ─── Layout（不适合原子类的复杂布局） ─── */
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
  display: none;
  font-size: var(--fs-lg);
  font-weight: 600;
  letter-spacing: -0.01em;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* ─── 搜索框（复杂布局组合） ─── */
.search-box {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: var(--bg-hover);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
}

/* 移动端搜索框无最小宽度（由 UnoCSS sm:min-w-240px 覆盖） */

.search-icon {
  font-size: 14px;
  opacity: 0.4;
}

/* 移动端搜索图标可点击（cursor-pointer 由 UnoCSS 原子类提供） */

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

/* ─── 用户头像（一次性样式） ─── */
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

/* ─── 登录链接（一次性样式） ─── */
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
</style>
