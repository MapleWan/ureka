<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { useNotesStore } from "@/stores/notes";
import { useTagsStore } from "@/stores/tags";
import { useCategoriesStore } from "@/stores/categories";
import NoteCard from "@/components/note/NoteCard.vue";
import Pagination from "@/components/common/Pagination.vue";
import SkeletonCard from "@/components/common/SkeletonCard.vue";
import EmptyState from "@/components/common/EmptyState.vue";
import { useLanguage } from "@/composables/useLanguage";

const router = useRouter();
const store = useNotesStore();
const tagsStore = useTagsStore();
const categoriesStore = useCategoriesStore();
const { t } = useLanguage();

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
  <div class="max-w-[var(--content-max)] mx-auto p-6">
    <!-- Header + Toolbar -->
    <header class="flex items-center justify-between mb-5">
      <h1 class="text-4xl font-700 text-text-primary tracking-tight line-height-tight">{{ t("nav.notes") }}</h1>
      <button class="btn-new" @click="goToNew">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true" class="w-4 h-4"><path d="M12 5v14M5 12h14" /></svg>
        {{ t("common.create") }}
      </button>
    </header>

    <div class="flex items-center justify-between mb-3 flex-wrap gap-2">
      <div class="flex items-center gap-2">
        <!-- Filter: All / Pinned -->
        <div class="filter-group">
          <button
            :class="store.pinned === 'all' ? 'filter-btn-active' : 'filter-btn'"
            @click="store.setPinnedFilter('all')"
          >
            {{ t("note.all") }}
          </button>
          <button
            :class="store.pinned === 'pinned' ? 'filter-btn-active' : 'filter-btn'"
            @click="store.setPinnedFilter('pinned')"
          >
            {{ t("note.pinned") }}
          </button>
        </div>

        <!-- Tag filter dropdown -->
        <select
          class="select-base"
          :value="store.tagId || ''"
          @change="store.setTagFilter(($event.target as HTMLSelectElement).value || null)"
        >
          <option value="">{{ t("note.allTags") }}</option>
          <option v-for="tag in tagsStore.tags" :key="tag.id" :value="tag.id">
            {{ tag.name }}
          </option>
        </select>

        <!-- Category filter dropdown -->
        <select
          class="select-base"
          :value="store.categoryId || ''"
          @change="store.setCategoryFilter(($event.target as HTMLSelectElement).value || null)"
        >
          <option value="">{{ t("note.allCategories") }}</option>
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
        class="select-base"
        :value="store.sort"
        @change="store.setSort(($event.target as HTMLSelectElement).value)"
      >
        <option value="-updated_at">{{ t("note.sortRecent") }}</option>
        <option value="updated_at">{{ t("note.sortOld") }}</option>
        <option value="-created_at">{{ t("note.sortRecentCreated") }}</option>
        <option value="created_at">{{ t("note.sortOldCreated") }}</option>
        <option value="title">{{ t("note.sortTitle") }}</option>
      </select>
    </div>

    <!-- Active filter indicators -->
    <div v-if="hasActiveFilter" class="flex flex-wrap gap-1.5 mb-4">
      <div v-if="activeTagName" class="flex items-center gap-1.5 px-2.5 py-1 bg-bg-hover rounded-sm text-xs text-text-secondary">
        <span>{{ t("note.tagFilter") }}: <strong>{{ activeTagName }}</strong></span>
        <button class="px-2 py-0.5 bg-transparent border-1 border-border-default rounded-xs text-text-muted text-xs cursor-pointer hover:border-text-muted hover:text-text-primary" @click="store.clearTagFilter()">✕</button>
      </div>
      <div v-if="activeCategoryName" class="flex items-center gap-1.5 px-2.5 py-1 bg-bg-hover rounded-sm text-xs text-text-secondary">
        <span>{{ t("note.categoryFilter") }}: <strong>{{ activeCategoryName }}</strong></span>
        <button class="px-2 py-0.5 bg-transparent border-1 border-border-default rounded-xs text-text-muted text-xs cursor-pointer hover:border-text-muted hover:text-text-primary" @click="store.clearCategoryFilter()">✕</button>
      </div>
    </div>

    <!-- Loading state -->
    <SkeletonCard v-if="store.loading && store.notes.length === 0" :count="6" />

    <!-- Empty state -->
    <EmptyState
      v-else-if="!store.loading && store.notes.length === 0"
      icon="📝"
      :title="t('note.noNotes')"
      :description="t('note.noNotesDesc')"
      :action-label="t('note.createFirst')"
      action-path="/notes/new"
    />

    <!-- Card grid（UnoCSS 响应式变体替代 @media） -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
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
