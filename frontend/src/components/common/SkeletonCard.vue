<script setup lang="ts">
const props = withDefaults(defineProps<{
  count?: number;
}>(), {
  count: 1,
});
</script>

<template>
  <div class="skeleton-grid">
    <div v-for="i in props.count" :key="i" class="skeleton-card">
      <!-- 标题行 -->
      <div class="skeleton-line skeleton-title" />
      <!-- 摘要行 -->
      <div class="skeleton-line skeleton-excerpt" />
      <div class="skeleton-line skeleton-excerpt skeleton-excerpt--short" />
      <!-- 标签区 -->
      <div class="skeleton-tags">
        <div class="skeleton-tag" />
        <div class="skeleton-tag skeleton-tag--small" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(1, 1fr);
  gap: 16px;
}

@media (min-width: 640px) {
  .skeleton-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1024px) {
  .skeleton-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

.skeleton-card {
  padding: 20px;
  background: var(--card-bg);
  border: var(--card-border, 1px solid var(--border-subtle));
  border-radius: var(--radius-md);
  box-shadow: var(--card-shadow);
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.skeleton-line {
  height: 14px;
  border-radius: var(--radius-xs);
  background: linear-gradient(
    90deg,
    var(--skeleton-from) 25%,
    var(--skeleton-to) 50%,
    var(--skeleton-from) 75%
  );
  background-size: 200% 100%;
  animation: shimmer 1.5s ease-in-out infinite;
}

.skeleton-title {
  width: 65%;
  height: 18px;
}

.skeleton-excerpt {
  width: 90%;
}

.skeleton-excerpt--short {
  width: 70%;
}

.skeleton-tags {
  display: flex;
  gap: 8px;
  margin-top: 4px;
}

.skeleton-tag {
  width: 52px;
  height: 22px;
  border-radius: var(--radius-xs);
  background: linear-gradient(
    90deg,
    var(--skeleton-from) 25%,
    var(--skeleton-to) 50%,
    var(--skeleton-from) 75%
  );
  background-size: 200% 100%;
  animation: shimmer 1.5s ease-in-out infinite;
}

.skeleton-tag--small {
  width: 36px;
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
