<script setup lang="ts">
import { ref } from "vue";

const theme = ref(
  document.documentElement.getAttribute("data-theme") || "light"
);

function toggleTheme() {
  const next = theme.value === "light" ? "dark" : "light";
  theme.value = next;
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem("theme", next);
}
</script>

<template>
  <header class="header-base">
    <!-- Left: Breadcrumb / page context -->
    <div class="header-left">
      <span class="header-title">{{ $route.meta.title || "ureka" }}</span>
    </div>

    <!-- Right: Actions -->
    <div class="header-right">
      <!-- Global search -->
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input
          type="text"
          placeholder="Search (Ctrl+K)"
          class="search-input"
        />
        <kbd class="search-kbd">⌘K</kbd>
      </div>

      <!-- Theme toggle -->
      <button class="header-btn" @click="toggleTheme" :title="theme === 'light' ? 'Switch to dark' : 'Switch to light'">
        {{ theme === "light" ? "🌙" : "☀️" }}
      </button>

      <!-- New Note -->
      <button class="btn-primary text-sm">
        + New
      </button>

      <!-- User avatar (placeholder) -->
      <div class="user-avatar-placeholder">?</div>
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

.search-icon {
  font-size: 14px;
  opacity: 0.4;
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

.user-avatar-placeholder {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-full);
  background: var(--bg-hover);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: var(--text-muted);
  font-weight: 600;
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
