<script setup lang="ts">
import { onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useSearchStore } from "@/stores/search";
import NoteCard from "@/components/note/NoteCard.vue";

const route = useRoute();
const router = useRouter();
const searchStore = useSearchStore();

onMounted(() => {
  const q = route.query.q;
  if (q && typeof q === "string") {
    searchStore.setQuery(q);
    searchStore.search();
  }
});

watch(
  () => route.query.q,
  (newQ) => {
    if (newQ && typeof newQ === "string" && newQ !== searchStore.query) {
      searchStore.setQuery(newQ);
      searchStore.search();
    }
  }
);

function onPageChange(p: number) {
  searchStore.setPage(p);
}
</script>

<template>
  <div class="search-results-view">
    <!-- 页面标题 -->
    <header class="search-header">
      <h1 class="search-title">
        搜索结果：<span class="search-query">"{{ searchStore.query }}"</span>
      </h1>
      <span v-if="searchStore.total > 0" class="search-count">
        共 {{ searchStore.total }} 条结果
      </span>
    </header>

    <!-- 加载中 -->
    <div v-if="searchStore.loading" class="search-loading">
      <div class="skeleton-grid">
        <div v-for="i in 4" :key="i" class="skeleton-card" />
      </div>
    </div>

    <!-- 空结果 -->
    <div v-else-if="searchStore.isEmpty" class="search-empty">
      <div class="empty-icon">🔍</div>
      <p class="empty-text">未找到与 "{{ searchStore.query }}" 相关的笔记</p>
    </div>

    <!-- 错误 -->
    <div v-else-if="searchStore.error" class="search-error">
      <p>{{ searchStore.error }}</p>
    </div>

    <!-- 搜索结果 -->
    <div v-else class="search-grid">
      <NoteCard
        v-for="note in searchStore.results"
        :key="note.id"
        :note="note"
      />
    </div>

    <!-- 分页 -->
    <div v-if="searchStore.total > searchStore.pageSize" class="search-pagination">
      <button
        :disabled="searchStore.page <= 1"
        class="pagination-btn"
        @click="onPageChange(searchStore.page - 1)"
      >
        上一页
      </button>
      <span class="pagination-info">
        {{ searchStore.page }} / {{ Math.ceil(searchStore.total / searchStore.pageSize) }}
      </span>
      <button
        :disabled="searchStore.page >= Math.ceil(searchStore.total / searchStore.pageSize)"
        class="pagination-btn"
        @click="onPageChange(searchStore.page + 1)"
      >
        下一页
      </button>
    </div>
  </div>
</template>

<style scoped>
.search-results-view {
  max-width: 960px;
  margin: 0 auto;
  padding: 32px 40px;
}

.search-header {
  margin-bottom: 24px;
}

.search-title {
  font-size: var(--fs-xl);
  font-weight: 700;
  color: var(--text-primary);
}

.search-query {
  color: var(--accent);
}

.search-count {
  font-size: var(--fs-sm);
  color: var(--text-muted);
  margin-top: 4px;
  display: block;
}

.search-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.search-empty,
.search-error {
  text-align: center;
  padding: 64px 0;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.empty-text {
  color: var(--text-muted);
  font-size: var(--fs-base);
}

.search-error {
  color: var(--danger);
}

.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.skeleton-card {
  height: 160px;
  background: var(--bg-hover);
  border-radius: var(--radius-md);
  animation: pulse 1.5s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 0.4; }
  50% { opacity: 0.8; }
}

.search-pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 32px;
}

.pagination-btn {
  padding: 8px 16px;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-primary);
  color: var(--text-primary);
  cursor: pointer;
  font-size: var(--fs-sm);
  transition: all var(--transition-fast);
}

.pagination-btn:hover:not(:disabled) {
  border-color: var(--accent);
  color: var(--accent);
}

.pagination-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.pagination-info {
  font-size: var(--fs-sm);
  color: var(--text-secondary);
}
</style>
