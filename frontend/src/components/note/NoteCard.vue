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
    class="p-5 bg-bg-card rounded-lg shadow-md cursor-pointer transition-base transition-transform hover:shadow-lg hover:-translate-y-1px"
    :class="{ 'border-1 border-border-accent': note.is_pinned, 'border-1 border-transparent': !note.is_pinned }"
    @click="openNote"
  >
    <div class="flex items-start justify-between gap-2 mb-2">
      <h3 class="text-lg font-600 text-text-primary line-height-compact overflow-hidden text-ellipsis whitespace-nowrap flex-1">{{ note.title || "Untitled" }}</h3>
      <svg
        v-if="note.is_pinned"
        class="w-3.5 h-3.5 text-accent flex-shrink-0 mt-0.5"
        viewBox="0 0 24 24"
        fill="currentColor"
        aria-label="Pinned"
      >
        <path d="M16 12V4h1V2H7v2h1v8l-2 2v2h5.2v6h1.6v-6H18v-2l-2-2Z" />
      </svg>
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
      <span>{{ note.word_count }} words</span>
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
</style>
