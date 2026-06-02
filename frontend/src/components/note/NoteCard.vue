<script setup lang="ts">
import { computed, ref } from "vue";
import { useRouter } from "vue-router";
import { useNotesStore } from "@/stores/notes";
import { useLanguage } from "@/composables/useLanguage";
import type { Note } from "@/types";

const props = defineProps<{ note: Note }>();
const router = useRouter();
const notesStore = useNotesStore();
const { t, locale } = useLanguage();

const isDeleting = ref(false);

const formattedDate = computed(() => {
  const d = new Date(props.note.updated_at);
  const now = new Date();
  const diff = now.getTime() - d.getTime();
  const days = Math.floor(diff / 86400000);

  if (days === 0) return t("date.today");
  if (days === 1) return t("date.yesterday");
  if (days < 7) return t("date.daysAgo", { n: days });
  return d.toLocaleDateString(locale.value === "zh-CN" ? "zh-CN" : "en-US", { month: "short", day: "numeric" });
});

function openNote() {
  router.push(`/notes/${props.note.id}`);
}

async function handleTogglePin(e: MouseEvent) {
  e.stopPropagation();
  try {
    await notesStore.togglePin(props.note.id);
  } catch {
    // 操作失败静默忽略
  }
}

async function handleDelete(e: MouseEvent) {
  e.stopPropagation();
  if (!window.confirm(t("note.confirmDelete"))) return;

  isDeleting.value = true;
  try {
    await notesStore.deleteNote(props.note.id);
  } catch {
    // 删除失败静默忽略
  } finally {
    isDeleting.value = false;
  }
}
</script>

<template>
  <article
    class="p-5 bg-bg-card rounded-lg shadow-md cursor-pointer transition-base transition-transform hover:shadow-lg hover:-translate-y-1px"
    :class="{ 'border-1 border-border-accent': note.is_pinned, 'border-1 border-transparent': !note.is_pinned }"
    @click="openNote"
  >
    <div class="flex items-start justify-between gap-2 mb-2">
      <h3 class="text-lg font-600 text-text-primary line-height-compact overflow-hidden text-ellipsis whitespace-nowrap flex-1">{{ note.title || "Untitled" }}</h3>
      <div class="flex items-center gap-1 flex-shrink-0">
        <!-- 置顶切换 -->
        <button
          class="card-action-btn"
          :class="{ 'card-action-btn--active': note.is_pinned }"
          :title="note.is_pinned ? t('note.unpin') : t('note.pin')"
          @click="handleTogglePin"
        >
          <svg viewBox="0 0 24 24" fill="currentColor">
            <path d="M16 12V4h1V2H7v2h1v8l-2 2v2h5.2v6h1.6v-6H18v-2l-2-2Z" />
          </svg>
        </button>
        <!-- 编辑 -->
        <button class="card-action-btn" :title="t('common.edit')" @click.stop="openNote">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/><path d="m15 5 4 4"/></svg>
        </button>
        <!-- 删除 -->
        <button class="card-action-btn card-action-btn--danger" :title="t('common.delete')" :disabled="isDeleting" @click="handleDelete">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
        </button>
      </div>
    </div>

    <p class="text-sm text-text-secondary line-height-relaxed line-clamp-2 overflow-hidden mb-3">{{ note.excerpt || "No content yet" }}</p>

    <!-- Tag pills -->
    <div v-if="note.tags && note.tags.length > 0" class="flex flex-wrap gap-1 mb-2">
      <span
        v-for="tag in note.tags.slice(0, 3)"
        :key="tag.id"
        class="px-1.5 py-0.5 rounded-full text-11px font-500"
        :style="{ background: tag.color + '18', color: tag.color }"
      >
        {{ tag.name }}
      </span>
      <span v-if="note.tags.length > 3" class="px-1.5 py-0.5 rounded-full text-11px font-500 text-text-muted bg-bg-hover">
        +{{ note.tags.length - 3 }}
      </span>
    </div>

    <div class="flex items-center gap-1 text-xs text-text-muted">
      <span>{{ formattedDate }}</span>
      <span class="text-border-default">·</span>
      <span>{{ note.word_count }} {{ t("note.words") }}</span>
      <template v-if="note.is_indexed">
        <span class="text-border-default">·</span>
        <span v-if="note.indexing_status === 'indexed'" class="text-11px text-green-600">🧬 {{ t("note.indexed") }}</span>
        <span v-else-if="note.indexing_status === 'pending'" class="text-11px text-amber-600">🧬 {{ t("note.indexing") }}</span>
        <span v-else-if="note.indexing_status === 'failed'" class="text-11px text-red-500 cursor-help" :title="note.indexing_error || t('note.indexFailed')">🧬 {{ t("note.indexFailed") }}</span>
      </template>
    </div>
  </article>
</template>

<style scoped>
/* UnoCSS presetUno 不包含 line-clamp，需要手动定义 */
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

/* ─── 卡片操作按钮 ─── */
.card-action-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  background: transparent;
  border: none;
  border-radius: var(--radius-xs);
  color: var(--text-muted);
  cursor: pointer;
  transition: all var(--transition-fast);
  padding: 0;
}

.card-action-btn svg {
  width: 14px;
  height: 14px;
}

.card-action-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.card-action-btn--active {
  color: var(--accent);
}

.card-action-btn--active:hover {
  color: var(--accent-hover);
  background: var(--accent-soft, rgba(184, 134, 11, 0.1));
}

.card-action-btn--danger:hover {
  background: var(--error-soft);
  color: var(--error);
}

.card-action-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}
</style>
