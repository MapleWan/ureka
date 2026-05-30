<script setup lang="ts">
defineProps<{
  clickable?: boolean;
}>();
</script>

<template>
  <div :class="['card', { clickable }]">
    <slot />
  </div>
</template>

<style scoped>
.card {
  background: var(--card-bg);
  border-radius: var(--radius-md);
  box-shadow: var(--card-shadow);
  border: var(--card-border);
  padding: 16px;
  transition: all var(--transition-base);
}

.card.clickable {
  cursor: pointer;
}

.card.clickable:hover {
  box-shadow: var(--shadow-lg);
  transform: translateY(-1px);
}
</style>
