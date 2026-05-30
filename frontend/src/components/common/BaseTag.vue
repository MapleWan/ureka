<script setup lang="ts">
defineProps<{
  variant?: "normal" | "ai";
  clickable?: boolean;
}>();
</script>

<template>
  <span :class="['tag', `tag-${variant || 'normal'}`, { clickable }]">
    <slot />
  </span>
</template>

<style scoped>
.tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 10px;
  border-radius: var(--radius-full);
  font-size: var(--fs-xs);
  font-weight: 500;
  line-height: var(--lh-normal);
  transition: all var(--transition-fast);
}

.tag-normal {
  background: var(--tag-bg);
  color: var(--tag-text);
}

.tag-ai {
  background: var(--tag-ai-bg);
  color: var(--tag-ai-text);
}

.tag.clickable {
  cursor: pointer;
}

.tag.clickable:hover {
  filter: brightness(0.95);
}
</style>
