<script setup lang="ts">
import { ref, computed } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useSearchStore } from "@/stores/search";
import { useLanguage } from "@/composables/useLanguage";

const router = useRouter();
const route = useRoute();
const searchStore = useSearchStore();
const { t, locale } = useLanguage();

const sidebarQuery = ref("");
const sidebarInputPlaceholder = computed(() => locale.value === "zh-CN" ? "搜索笔记…" : "Search notes…");

function onSidebarSearchFocus() { searchStore.openOverlay(); }
function onSidebarSearchKeydown(e: KeyboardEvent) {
  if (e.key === "Enter") {
    e.preventDefault();
    const q = sidebarQuery.value.trim();
    if (q) router.push(`/search?q=${encodeURIComponent(q)}`);
  }
}

const sections = computed(() => [
  {
    label: t("nav.notes"),
    items: [
      { label: t("nav.notes"), icon: "📝", path: "/notes" },
      { label: t("nav.daily"), icon: "📅", path: "/daily" },
      { label: t("nav.tags"), icon: "🏷️", path: "/tags" },
      { label: t("nav.categories"), icon: "📂", path: "/categories" },
    ],
  },
  {
    label: t("nav.discovery"),
    items: [
      { label: t("nav.discovery"), icon: "✨", path: "/discovery" },
      { label: t("nav.graph"), icon: "🔗", path: "/graph" },
      { label: t("nav.chat"), icon: "💬", path: "/chat" },
    ],
  },
  {
    label: t("nav.settings"),
    items: [
      { label: t("nav.imports"), icon: "📥", path: "/imports" },
      { label: t("nav.settings"), icon: "⚙️", path: "/settings" },
    ],
  },
]);

function navigate(path: string) {
  router.push(path);
}
</script>

<template>
  <!--
    响应式定位：
    - 移动端（< 640px）：fixed overlay 模式（z-20）
    - 平板/桌面端（≥ 640px）：正常文档流（sm:relative sm:z-10）
  -->
  <aside
    class="fixed top-0 left-0 z-20 sm:relative sm:z-10 w-[var(--sidebar-width)] min-w-[var(--sidebar-width)] h-screen flex flex-col transition-transform transition-slow"
    style="background-color: var(--sidebar-bg); border-right: 1px solid var(--sidebar-border)"
  >
    <!-- Brand -->
    <div class="flex items-center gap-2.5 px-5 py-4 border-b-1 border-[var(--sidebar-border)]">
      <span class="text-accent text-xl font-600">✦</span>
      <span class="text-lg font-600 tracking-tight">ureka</span>
    </div>

    <!-- Search -->
    <div class="px-4 py-3 relative">
      <span class="absolute left-7 top-1/2 -translate-y-1/2 text-14px opacity-50 pointer-events-none">🔍</span>
      <input
        v-model="sidebarQuery"
        type="text"
        :placeholder="sidebarInputPlaceholder"
        class="sidebar-search-input"
        @focus="onSidebarSearchFocus"
        @keydown="onSidebarSearchKeydown"
      />
    </div>

    <!-- Navigation -->
    <nav class="flex-1 overflow-y-auto px-3 py-2 flex flex-col gap-0.5">
      <div v-for="section in sections" :key="section.label" class="mb-2">
        <div class="pt-2 pr-3 pb-1 pl-3 text-xs font-600 text-text-muted uppercase tracking-wider">{{ section.label }}</div>
        <div
          v-for="item in section.items"
          :key="item.path"
          :class="route.path.startsWith(item.path) && item.path !== '/' ? 'nav-item-active' : 'nav-item'"
          @click="navigate(item.path)"
        >
          <span class="w-4.5 text-center flex-shrink-0 text-14px">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </div>
      </div>
    </nav>

    <!-- Footer -->
    <div class="px-4 py-3 border-t-1 border-[var(--sidebar-border)] flex gap-2">
      <button class="btn-primary flex-1 text-xs font-600" @click="navigate('/notes')">
        + New Note
      </button>
    </div>
  </aside>
</template>

<style scoped>
/* ─── 搜索输入框（含 :focus 和 ::placeholder 伪元素，不适合原子类） ─── */
.sidebar-search-input {
  width: 100%;
  padding: 8px 12px 8px 36px;
  background: var(--bg-hover);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 14px;
  font-weight: 400;
  outline: none;
  transition: all var(--transition-fast);
}

.sidebar-search-input::placeholder {
  color: var(--text-muted);
}

.sidebar-search-input:focus {
  border-color: var(--accent);
  box-shadow: var(--focus-ring);
}

/* ─── 激活导航项左侧装饰条（::before 伪元素，不适合原子类） ─── */
.nav-item-active {
  position: relative;
}

.nav-item-active::before {
  content: "";
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 20px;
  background: var(--accent);
  border-radius: 0 var(--radius-xs) var(--radius-xs) 0;
}
</style>
