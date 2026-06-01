<script setup lang="ts">
import { ref } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useSearchStore } from "@/stores/search";

const router = useRouter();
const route = useRoute();
const searchStore = useSearchStore();

// 侧边栏搜索
const sidebarQuery = ref("");

function onSidebarSearchFocus() {
  // 聚焦时打开全局搜索弹层
  searchStore.openOverlay();
}

function onSidebarSearchKeydown(e: KeyboardEvent) {
  if (e.key === "Enter") {
    e.preventDefault();
    const q = sidebarQuery.value.trim();
    if (q) {
      router.push(`/search?q=${encodeURIComponent(q)}`);
    }
  }
}

interface NavItem {
  label: string;
  icon: string;
  path: string;
}

const sections: { label: string; items: NavItem[] }[] = [
  {
    label: "Library",
    items: [
      { label: "Notes", icon: "📝", path: "/notes" },
      { label: "Daily", icon: "📅", path: "/daily" },
      { label: "Tags", icon: "🏷️", path: "/tags" },
      { label: "Categories", icon: "📂", path: "/categories" },
    ],
  },
  {
    label: "Discover",
    items: [
      { label: "Discovery", icon: "✨", path: "/discovery" },
      { label: "Graph", icon: "🔗", path: "/graph" },
      { label: "Chat", icon: "💬", path: "/chat" },
    ],
  },
  {
    label: "Tools",
    items: [
      { label: "Imports", icon: "📥", path: "/imports" },
      { label: "Settings", icon: "⚙️", path: "/settings" },
    ],
  },
];

function navigate(path: string) {
  router.push(path);
}
</script>

<template>
  <aside class="sidebar-base">
    <!-- Brand -->
    <div class="sidebar-brand">
      <span class="text-accent text-xl font-600">✦</span>
      <span class="text-lg font-600 tracking-tight">ureka</span>
    </div>

    <!-- Search -->
    <div class="sidebar-search">
      <span class="sidebar-search-icon">🔍</span>
      <input
        v-model="sidebarQuery"
        type="text"
        placeholder="搜索笔记..."
        class="sidebar-search-input"
        @focus="onSidebarSearchFocus"
        @keydown="onSidebarSearchKeydown"
      />
    </div>

    <!-- Navigation -->
    <nav class="sidebar-nav">
      <div v-for="section in sections" :key="section.label" class="nav-section">
        <div class="nav-section-label">{{ section.label }}</div>
        <div
          v-for="item in section.items"
          :key="item.path"
          :class="route.path.startsWith(item.path) && item.path !== '/' ? 'nav-item-active' : 'nav-item'"
          @click="navigate(item.path)"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </div>
      </div>
    </nav>

    <!-- Footer -->
    <div class="sidebar-footer">
      <button class="quick-action-btn primary" @click="navigate('/notes')">
        + New Note
      </button>
    </div>
  </aside>
</template>

<style scoped>
.sidebar-base {
  width: var(--sidebar-width);
  min-width: var(--sidebar-width);
  height: 100vh;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--sidebar-border);
  display: flex;
  flex-direction: column;
  z-index: 10;
  transition: transform var(--transition-slow);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 20px;
  border-bottom: 1px solid var(--sidebar-border);
}

.sidebar-search {
  padding: 12px 16px;
  position: relative;
}

.sidebar-search-icon {
  position: absolute;
  left: 28px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 14px;
  opacity: 0.5;
  pointer-events: none;
}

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

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: 8px 12px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.nav-section {
  margin-bottom: 8px;
}

.nav-section-label {
  padding: 8px 12px 4px;
  font-size: var(--fs-xs);
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-size: var(--fs-base);
  font-weight: 500;
  transition: all var(--transition-fast);
  cursor: pointer;
  user-select: none;
  position: relative;
}

.nav-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.nav-item-active {
  composes: nav-item;
  background: var(--bg-active);
  color: var(--accent);
  font-weight: 600;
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

.nav-icon {
  width: 18px;
  text-align: center;
  flex-shrink: 0;
  font-size: 14px;
}

.sidebar-footer {
  padding: 12px 16px;
  border-top: 1px solid var(--sidebar-border);
  display: flex;
  gap: 8px;
}

.quick-action-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px;
  border-radius: var(--radius-sm);
  font-size: var(--fs-xs);
  font-weight: 600;
  color: var(--text-secondary);
  background: var(--bg-hover);
  transition: all var(--transition-fast);
  cursor: pointer;
}

.quick-action-btn:hover {
  background: var(--bg-active);
  color: var(--text-primary);
}

.quick-action-btn.primary {
  background: var(--accent);
  color: var(--btn-primary-text);
}

.quick-action-btn.primary:hover {
  filter: brightness(1.1);
}
</style>
