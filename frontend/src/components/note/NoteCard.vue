<script setup lang="ts">
import { computed } from "vue";
import { useRouter } from "vue-router";
import type { Note } from "@/types";

const props = defineProps<{ note: Note }>();
const router = useRouter();

const formattedDate = computed(() => {
  const d = new Date(props.note.updated_at);
  const now = new Date();
  const diff = now.getTime() - d.getTime();
  const days = Math.floor(diff / 86400000);

  if (days === 0) return "Today";
  if (days === 1) return "Yesterday";
  if (days < 7) return `${days}d ago`;
  return d.toLocaleDateString("zh-CN", { month: "short", day: "numeric" });
});

function openNote() {
  router.push(`/notes/${props.note.id}`);
}
</script>

<template>
  <article
    class="note-card"
    :class="{ 'note-card--pinned': note.is_pinned }"
    @click="openNote"
  >
    <div class="note-card__header">
      <h3 class="note-card__title">{{ note.title || "Untitled" }}</h3>
      <svg
        v-if="note.is_pinned"
        class="note-card__pin-icon"
        viewBox="0 0 24 24"
        fill="currentColor"
        aria-label="Pinned"
      >
        <path d="M16 12V4h1V2H7v2h1v8l-2 2v2h5.2v6h1.6v-6H18v-2l-2-2Z" />
      </svg>
    </div>

    <p class="note-card__excerpt">{{ note.excerpt || "No content yet" }}</p>

    <!-- Tag pills -->
    <div v-if="note.tags && note.tags.length > 0" class="note-card__tags">
      <span
        v-for="tag in note.tags.slice(0, 3)"
        :key="tag.id"
        class="note-card__tag"
        :style="{ background: tag.color + '18', color: tag.color }"
      >
        {{ tag.name }}
      </span>
      <span v-if="note.tags.length > 3" class="note-card__tag-more">
        +{{ note.tags.length - 3 }}
      </span>
    </div>

    <div class="note-card__meta">
      <span>{{ formattedDate }}</span>
      <span class="note-card__dot">·</span>
      <span>{{ note.word_count }} words</span>
    </div>
  </article>
</template>

<style scoped>
.note-card {
  padding: 20px;
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  box-shadow: var(--card-shadow);
  border: var(--card-border);
  cursor: pointer;
  transition: box-shadow var(--transition-base), transform var(--transition-fast);
}

.note-card:hover {
  box-shadow: var(--shadow-lg);
  transform: translateY(-1px);
}

.note-card--pinned {
  border-color: var(--border-accent);
}

.note-card__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}

.note-card__title {
  font-size: var(--fs-lg);
  font-weight: 600;
  color: var(--text-primary);
  line-height: var(--lh-compact);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.note-card__pin-icon {
  width: 14px;
  height: 14px;
  color: var(--accent);
  flex-shrink: 0;
  margin-top: 3px;
}

.note-card__excerpt {
  font-size: var(--fs-sm);
  color: var(--text-secondary);
  line-height: var(--lh-relaxed);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 12px;
}

.note-card__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-bottom: 8px;
}

.note-card__tag {
  padding: 2px 7px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 500;
}

.note-card__tag-more {
  padding: 2px 7px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 500;
  color: var(--text-muted);
  background: var(--bg-hover);
}

.note-card__meta {
  font-size: var(--fs-xs);
  color: var(--text-muted);
  line-height: var(--lh-normal);
  display: flex;
  align-items: center;
  gap: 4px;
}

.note-card__dot {
  color: var(--border-default);
}
</style>
