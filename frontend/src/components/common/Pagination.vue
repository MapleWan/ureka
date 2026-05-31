<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{
  currentPage: number;
  total: number;
  pageSize: number;
}>();

const emit = defineEmits<{
  "page-change": [page: number];
}>();

const totalPages = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)));

const pages = computed(() => {
  const current = props.currentPage;
  const total = totalPages.value;
  const range: (number | "...")[] = [];

  if (total <= 7) {
    for (let i = 1; i <= total; i++) range.push(i);
  } else {
    range.push(1);
    if (current > 3) range.push("...");
    for (
      let i = Math.max(2, current - 1);
      i <= Math.min(total - 1, current + 1);
      i++
    ) {
      range.push(i);
    }
    if (current < total - 2) range.push("...");
    range.push(total);
  }

  return range;
});

function goTo(page: number) {
  if (page >= 1 && page <= totalPages.value) {
    emit("page-change", page);
  }
}
</script>

<template>
  <nav v-if="totalPages > 1" class="pagination" aria-label="Pagination">
    <button
      class="pagination__btn"
      :disabled="currentPage <= 1"
      @click="goTo(currentPage - 1)"
    >
      Prev
    </button>

    <template v-for="(p, idx) in pages" :key="idx">
      <span v-if="p === '...'" class="pagination__ellipsis">...</span>
      <button
        v-else
        class="pagination__btn pagination__page"
        :class="{ 'pagination__page--active': p === currentPage }"
        @click="goTo(p)"
      >
        {{ p }}
      </button>
    </template>

    <button
      class="pagination__btn"
      :disabled="currentPage >= totalPages"
      @click="goTo(currentPage + 1)"
    >
      Next
    </button>
  </nav>
</template>

<style scoped>
.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  margin-top: 24px;
}

.pagination__btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 36px;
  height: 36px;
  padding: 0 8px;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 500;
  color: var(--text-secondary);
  background: transparent;
  border: 1px solid var(--border-subtle);
  cursor: pointer;
  transition: background var(--transition-fast), color var(--transition-fast);
}

.pagination__btn:hover:not(:disabled) {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.pagination__btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.pagination__page--active {
  background: var(--accent);
  color: #ffffff;
  border-color: var(--accent);
}

.pagination__page--active:hover:not(:disabled) {
  background: var(--accent-hover);
  color: #ffffff;
}

.pagination__ellipsis {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  color: var(--text-muted);
  font-size: var(--fs-sm);
}
</style>
