<script setup lang="ts">
const props = withDefaults(defineProps<{
  count?: number;
}>(), {
  count: 1,
});
</script>

<template>
  <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
    <div v-for="i in props.count" :key="i" class="p-5 bg-bg-card border-border-subtle rounded-lg shadow-md flex flex-col gap-2.5">
      <!-- 标题行 -->
      <div class="skeleton-shimmer rounded-xs w-65% h-18px" />
      <!-- 摘要行 -->
      <div class="skeleton-shimmer rounded-xs w-90% h-14px" />
      <div class="skeleton-shimmer rounded-xs w-70% h-14px" />
      <!-- 标签区 -->
      <div class="flex gap-2 mt-1">
        <div class="skeleton-shimmer rounded-xs w-13 h-22px" />
        <div class="skeleton-shimmer rounded-xs w-9 h-22px" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.skeleton-shimmer {
  background: linear-gradient(
    90deg,
    var(--skeleton-from) 25%,
    var(--skeleton-to) 50%,
    var(--skeleton-from) 75%
  );
  background-size: 200% 100%;
  animation: shimmer 1.5s ease-in-out infinite;
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}
</style>
