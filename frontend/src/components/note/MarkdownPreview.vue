<script setup lang="ts">
import { computed } from "vue";
import { marked } from "marked";

const props = defineProps<{ content: string }>();

const html = computed(() => {
  if (!props.content) return "";
  return marked(props.content) as string;
});
</script>

<template>
  <div class="markdown-preview" v-html="html" />
</template>

<style scoped>
.markdown-preview :deep(h1) {
  font-size: var(--fs-3xl);
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 16px;
  line-height: var(--lh-compact);
}

.markdown-preview :deep(h2) {
  font-size: var(--fs-2xl);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
  line-height: var(--lh-compact);
}

.markdown-preview :deep(h3) {
  font-size: var(--fs-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
  line-height: var(--lh-normal);
}

.markdown-preview :deep(p) {
  font-size: var(--fs-base);
  color: var(--text-primary);
  line-height: var(--lh-relaxed);
  margin-bottom: 12px;
}

.markdown-preview :deep(strong) {
  font-weight: 600;
  color: var(--text-primary);
}

.markdown-preview :deep(code) {
  font-family: var(--font-mono);
  font-size: var(--fs-sm);
  background: var(--bg-hover);
  padding: 2px 6px;
  border-radius: var(--radius-xs);
  color: var(--text-primary);
}

.markdown-preview :deep(pre) {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 16px;
  overflow-x: auto;
  margin-bottom: 16px;
}

.markdown-preview :deep(pre code) {
  background: none;
  padding: 0;
  font-size: var(--fs-sm);
  line-height: var(--lh-relaxed);
}

.markdown-preview :deep(blockquote) {
  border-left: 3px solid var(--accent);
  padding-left: 16px;
  color: var(--text-secondary);
  margin-bottom: 12px;
  font-style: italic;
}

.markdown-preview :deep(ul),
.markdown-preview :deep(ol) {
  padding-left: 24px;
  margin-bottom: 12px;
  color: var(--text-primary);
  line-height: var(--lh-relaxed);
}

.markdown-preview :deep(li) {
  margin-bottom: 4px;
}

.markdown-preview :deep(a) {
  color: var(--accent);
  text-decoration: underline;
}

.markdown-preview :deep(img) {
  max-width: 100%;
  height: auto;
  border-radius: var(--radius-md);
}

.markdown-preview :deep(hr) {
  border: none;
  border-top: 1px solid var(--border-subtle);
  margin: 20px 0;
}

/* ─── Responsive ─── */
@media (max-width: 639px) {
  .markdown-preview :deep(h1) {
    font-size: var(--fs-2xl);
  }

  .markdown-preview :deep(h2) {
    font-size: var(--fs-xl);
  }

  .markdown-preview :deep(h3) {
    font-size: var(--fs-lg);
  }

  .markdown-preview :deep(pre) {
    padding: 12px;
    font-size: var(--fs-xs);
  }
}
</style>
