<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";

const router = useRouter();
const searchQuery = ref("");

function goHome() {
  router.push("/");
}

function onSearch() {
  const q = searchQuery.value.trim();
  if (q) {
    router.push(`/search?q=${encodeURIComponent(q)}`);
  }
}

function onSearchKeydown(e: KeyboardEvent) {
  if (e.key === "Enter") onSearch();
}
</script>

<template>
  <div class="not-found">
    <div class="nf-icon">
      <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10" />
        <path d="M16 16s-1.5-2-4-2-4 2-4 2" />
        <line x1="9" y1="9" x2="9.01" y2="9" />
        <line x1="15" y1="9" x2="15.01" y2="9" />
      </svg>
    </div>
    <h1 class="nf-code">404</h1>
    <p class="nf-text">Page not found</p>
    <p class="nf-hint">The page you're looking for doesn't exist or has been moved.</p>

    <!-- 快速搜索 -->
    <div class="nf-search">
      <span class="nf-search-icon">🔍</span>
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search your notes instead..."
        class="nf-search-input"
        @keydown="onSearchKeydown"
      />
    </div>

    <div class="nf-actions">
      <button class="nf-btn nf-btn--primary" @click="goHome">Go Home</button>
      <button class="nf-btn nf-btn--secondary" @click="router.back()">Go Back</button>
    </div>
  </div>
</template>

<style scoped>
.not-found {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  text-align: center;
  padding: 24px;
}

.nf-icon {
  color: var(--text-muted);
  margin-bottom: 16px;
  opacity: 0.6;
}

.nf-code {
  font-size: 6rem;
  font-weight: 700;
  color: var(--text-muted);
  letter-spacing: -0.04em;
  line-height: var(--lh-tight);
}

.nf-text {
  margin-top: 8px;
  font-size: var(--fs-xl);
  font-weight: 600;
  color: var(--text-primary);
}

.nf-hint {
  margin-top: 8px;
  font-size: var(--fs-sm);
  color: var(--text-muted);
  max-width: 320px;
}

.nf-search {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 24px;
  padding: 10px 16px;
  background: var(--bg-hover);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  width: 320px;
  max-width: 100%;
}

.nf-search-icon {
  font-size: 14px;
  opacity: 0.4;
}

.nf-search-input {
  border: none;
  background: none;
  outline: none;
  flex: 1;
  font-size: var(--fs-sm);
  color: var(--text-primary);
  font-family: inherit;
}

.nf-search-input::placeholder {
  color: var(--text-muted);
}

.nf-actions {
  display: flex;
  gap: 12px;
  margin-top: 24px;
}

.nf-btn {
  padding: 10px 24px;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 500;
  font-family: inherit;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.nf-btn--primary {
  background: var(--accent);
  color: #ffffff;
  border: none;
}

.nf-btn--primary:hover {
  filter: brightness(1.1);
}

.nf-btn--secondary {
  background: var(--bg-hover);
  color: var(--text-secondary);
  border: 1px solid var(--border-default);
}

.nf-btn--secondary:hover {
  background: var(--bg-active);
  color: var(--text-primary);
}
</style>
