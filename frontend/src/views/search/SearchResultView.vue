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
  <div class="max-w-240px mx-auto px-10 py-8">
    <!-- 页面标题 -->
    <header class="mb-6">
      <h1 class="text-xl font-700 text-text-primary">
        搜索结果：<span class="text-accent">"{{ searchStore.query }}"</span>
      </h1>
      <span v-if="searchStore.total > 0" class="block mt-1 text-sm text-text-muted">
        共 {{ searchStore.total }} 条结果
      </span>
    </header>

    <!-- 加载中 -->
    <div v-if="searchStore.loading" class="grid grid-cols-[repeat(auto-fill,minmax(280px,1fr))] gap-4">
      <div v-for="i in 4" :key="i" class="h-40 bg-bg-hover rounded-lg skeleton-pulse" />
    </div>

    <!-- 空结果 -->
    <div v-else-if="searchStore.isEmpty" class="text-center py-16">
      <div class="text-5xl mb-3">🔍</div>
      <p class="text-text-muted text-base">未找到与 "{{ searchStore.query }}" 相关的笔记</p>
    </div>

    <!-- 错误 -->
    <div v-else-if="searchStore.error" class="text-center py-16 text-error">
      <p>{{ searchStore.error }}</p>
    </div>

    <!-- 搜索结果 -->
    <div v-else class="grid grid-cols-[repeat(auto-fill,minmax(280px,1fr))] gap-4">
      <NoteCard
        v-for="note in searchStore.results"
        :key="note.id"
        :note="note"
      />
    </div>

    <!-- 分页 -->
    <div v-if="searchStore.total > searchStore.pageSize" class="flex items-center justify-center gap-4 mt-8">
      <button
        :disabled="searchStore.page <= 1"
        class="pagination-btn"
        @click="onPageChange(searchStore.page - 1)"
      >
        上一页
      </button>
      <span class="text-sm text-text-secondary">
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

.skeleton-pulse {
  animation: pulse 1.5s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 0.4; }
  50% { opacity: 0.8; }
}
</style>
