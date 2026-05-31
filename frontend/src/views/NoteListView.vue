<script setup lang="ts">
import { onMounted } from "vue";
import { useRouter } from "vue-router";
import { useNotesStore } from "@/stores/notes";
import NoteCard from "@/components/note/NoteCard.vue";
import Pagination from "@/components/common/Pagination.vue";

const router = useRouter();
const store = useNotesStore();

onMounted(() => {
  store.fetchNotes();
});

function goToNew() {
  router.push("/notes/new");
}
</script>

<template>
  <div class="list-page">
    <!-- Header + Toolbar -->
    <header class="list-header">
      <h1 class="list-title">Notes</h1>
      <button class="btn-new" @click="goToNew">
        <svg
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          aria-hidden="true"
        >
          <path d="M12 5v14M5 12h14" />
        </svg>
        New
      </button>
    </header>

    <div class="list-toolbar">
      <!-- Filter: All / Pinned -->
      <div class="filter-group">
        <button
          class="filter-btn"
          :class="{ 'filter-btn--active': store.pinned === 'all' }"
          @click="store.setPinnedFilter('all')"
        >
          All
        </button>
        <button
          class="filter-btn"
          :class="{ 'filter-btn--active': store.pinned === 'pinned' }"
          @click="store.setPinnedFilter('pinned')"
        >
          Pinned
        </button>
      </div>

      <!-- Sort dropdown -->
      <select
        class="sort-select"
        :value="store.sort"
        @change="store.setSort(($event.target as HTMLSelectElement).value)"
      >
        <option value="-updated_at">Recently updated</option>
        <option value="updated_at">Oldest updated</option>
        <option value="-created_at">Recently created</option>
        <option value="created_at">Oldest created</option>
        <option value="title">Title A-Z</option>
      </select>
    </div>

    <!-- Loading state -->
    <div v-if="store.loading && store.notes.length === 0" class="list-state">
      <p class="list-state__text">Loading notes...</p>
    </div>

    <!-- Empty state -->
    <div v-else-if="!store.loading && store.notes.length === 0" class="list-state">
      <svg
        class="list-state__icon"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="1.5"
        stroke-linecap="round"
        stroke-linejoin="round"
        aria-hidden="true"
      >
        <path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2Z" />
        <polyline points="14 2 14 8 20 8" />
        <line x1="16" y1="13" x2="8" y2="13" />
        <line x1="16" y1="17" x2="8" y2="17" />
        <line x1="10" y1="9" x2="8" y2="9" />
      </svg>
      <p class="list-state__text">No notes yet</p>
      <p class="list-state__hint">
        Start capturing your ideas — click "New" to create your first note.
      </p>
    </div>

    <!-- Card grid -->
    <div v-else class="note-grid">
      <NoteCard v-for="note in store.notes" :key="note.id" :note="note" />
    </div>

    <!-- Pagination -->
    <Pagination
      v-if="store.total > store.pageSize"
      :current-page="store.page"
      :total="store.total"
      :page-size="store.pageSize"
      @page-change="store.setPage"
    />
  </div>
</template>

<style scoped>
.list-page {
  max-width: var(--content-max);
  margin: 0 auto;
  padding: 24px;
}

/* ─── Header ─── */
.list-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.list-title {
  font-size: var(--fs-4xl);
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  line-height: var(--lh-tight);
}

.btn-new {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: var(--accent);
  color: #ffffff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
  transition: background var(--transition-base);
}

.btn-new:hover {
  background: var(--accent-hover);
}

.btn-new svg {
  width: 16px;
  height: 16px;
}

/* ─── Toolbar ─── */
.list-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.filter-group {
  display: flex;
  gap: 2px;
  background: var(--bg-hover);
  border-radius: var(--radius-sm);
  padding: 3px;
}

.filter-btn {
  padding: 5px 14px;
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: var(--fs-sm);
  font-weight: 500;
  font-family: inherit;
  border-radius: var(--radius-xs);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.filter-btn--active {
  background: var(--card-bg);
  color: var(--text-primary);
  box-shadow: var(--shadow-sm);
}

.sort-select {
  padding: 6px 12px;
  background: var(--input-bg);
  border: 1px solid var(--input-border);
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-size: var(--fs-sm);
  font-family: inherit;
  cursor: pointer;
  outline: none;
}

.sort-select:focus {
  border-color: var(--accent);
}

/* ─── Grid ─── */
.note-grid {
  display: grid;
  grid-template-columns: repeat(1, 1fr);
  gap: 16px;
}

@media (min-width: 640px) {
  .note-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1024px) {
  .note-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

/* ─── States ─── */
.list-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 64px 24px;
  text-align: center;
}

.list-state__icon {
  width: 48px;
  height: 48px;
  color: var(--text-muted);
  margin-bottom: 16px;
}

.list-state__text {
  font-size: var(--fs-lg);
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.list-state__hint {
  font-size: var(--fs-sm);
  color: var(--text-muted);
  max-width: 300px;
}
</style>
