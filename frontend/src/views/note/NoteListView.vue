<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { useNotesStore } from "@/stores/notes";
import { useTagsStore } from "@/stores/tags";
import { useCategoriesStore } from "@/stores/categories";
import NoteCard from "@/components/note/NoteCard.vue";
import Pagination from "@/components/common/Pagination.vue";

const router = useRouter();
const store = useNotesStore();
const tagsStore = useTagsStore();
const categoriesStore = useCategoriesStore();

onMounted(() => {
  store.fetchNotes();
  tagsStore.fetchTags();
  categoriesStore.fetchCategories();
});

const activeTagName = computed(() => {
  if (!store.tagId) return null;
  const tag = tagsStore.tags.find((t) => t.id === store.tagId);
  return tag?.name || null;
});

const activeCategoryName = computed(() => {
  if (!store.categoryId) return null;
  const find = (items: any[]): string | null => {
    for (const item of items) {
      if (item.id === store.categoryId) return item.name;
      if (item.children?.length) {
        const found = find(item.children);
        if (found) return found;
      }
    }
    return null;
  };
  return find(categoriesStore.categories);
});

// Flatten category tree for dropdown with indentation
const flatCategories = computed(() => {
  const result: { id: string; label: string }[] = [];
  const walk = (items: any[], depth: number) => {
    for (const item of items) {
      result.push({
        id: item.id,
        label: "— ".repeat(depth) + item.name,
      });
      if (item.children?.length) walk(item.children, depth + 1);
    }
  };
  walk(categoriesStore.categories, 0);
  return result;
});

const hasActiveFilter = computed(() => store.tagId || store.categoryId);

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
      <div class="list-toolbar__left">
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

        <!-- Tag filter dropdown -->
        <select
          class="sort-select"
          :value="store.tagId || ''"
          @change="store.setTagFilter(($event.target as HTMLSelectElement).value || null)"
        >
          <option value="">All tags</option>
          <option v-for="tag in tagsStore.tags" :key="tag.id" :value="tag.id">
            {{ tag.name }}
          </option>
        </select>

        <!-- Category filter dropdown -->
        <select
          class="sort-select"
          :value="store.categoryId || ''"
          @change="store.setCategoryFilter(($event.target as HTMLSelectElement).value || null)"
        >
          <option value="">All categories</option>
          <option
            v-for="cat in flatCategories"
            :key="cat.id"
            :value="cat.id"
            v-text="cat.label"
          />
        </select>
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

    <!-- Active filter indicators -->
    <div v-if="hasActiveFilter" class="active-filters">
      <div v-if="activeTagName" class="active-filter">
        <span>Tag: <strong>{{ activeTagName }}</strong></span>
        <button class="clear-filter-btn" @click="store.clearTagFilter()">✕</button>
      </div>
      <div v-if="activeCategoryName" class="active-filter">
        <span>Category: <strong>{{ activeCategoryName }}</strong></span>
        <button class="clear-filter-btn" @click="store.clearCategoryFilter()">✕</button>
      </div>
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
  margin-bottom: 12px;
  flex-wrap: wrap;
  gap: 8px;
}

.list-toolbar__left {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* ─── Active filter indicators ─── */
.active-filters {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 16px;
}

.active-filter {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  background: var(--bg-hover);
  border-radius: var(--radius-sm);
  font-size: var(--fs-xs);
  color: var(--text-secondary);
}

.clear-filter-btn {
  padding: 2px 8px;
  background: transparent;
  border: 1px solid var(--border-default);
  border-radius: var(--radius-xs);
  color: var(--text-muted);
  font-size: var(--fs-xs);
  font-family: inherit;
  cursor: pointer;
}

.clear-filter-btn:hover {
  border-color: var(--text-muted);
  color: var(--text-primary);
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
