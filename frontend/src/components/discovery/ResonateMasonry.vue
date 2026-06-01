<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { useWindowSize } from "@vueuse/core";
import api from "@/utils/api";
import type { ResonateItem } from "@/types";

const items = ref<ResonateItem[]>([]);
const loading = ref(true);

const { width } = useWindowSize();
const columns = computed(() => (width.value >= 1024 ? 3 : width.value >= 640 ? 2 : 1));

onMounted(async () => {
  try {
    const data = await api.get<{ items: ResonateItem[]; total: number }>(
      "/discovery/rediscover"
    );
    items.value = data.items.slice(0, 9);
  } catch {
    items.value = [];
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div v-if="loading" class="skeleton-grid">
    <div v-for="i in 6" :key="i" class="skeleton-item card-surface" />
  </div>

  <div v-else-if="items.length === 0" class="empty-state card-surface">
    <p>暂无灵感共振推荐，多写几篇笔记后再来看看 💡</p>
  </div>

  <div
    v-else
    class="masonry-grid"
    :style="{ columnCount: columns }"
  >
    <div
      v-for="item in items"
      :key="item.id"
      class="masonry-item card-surface"
    >
      <div class="item-header">
        <div
          class="similarity-dot"
          :style="{
            width: `${8 + item.similarity_score * 20}px`,
            height: `${8 + item.similarity_score * 20}px`,
          }"
        />
        <span class="similarity-label">
          关联度 {{ (item.similarity_score * 100).toFixed(0) }}%
        </span>
      </div>
      <h4 class="item-title">{{ item.title }}</h4>
      <p class="item-excerpt">{{ item.excerpt }}</p>
      <time class="item-time">{{ new Date(item.updated_at).toLocaleDateString("zh-CN") }}</time>
    </div>
  </div>
</template>

<style scoped>
.masonry-grid {
  column-gap: 16px;
}

.masonry-item {
  break-inside: avoid;
  margin-bottom: 16px;
  padding: 20px;
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: box-shadow 0.2s, transform 0.2s;
}

.masonry-item:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.item-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.similarity-dot {
  border-radius: 50%;
  background: var(--color-amber-500);
  flex-shrink: 0;
}

.similarity-label {
  font-size: var(--fs-xs);
  color: var(--color-amber-600);
  font-weight: 500;
}

.item-title {
  font-size: var(--fs-base);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px;
}

.item-excerpt {
  font-size: var(--fs-sm);
  color: var(--text-secondary);
  margin: 0 0 12px;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-time {
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.skeleton-item {
  height: 120px;
  border-radius: var(--radius-lg);
  animation: pulse 1.5s infinite;
}

.empty-state {
  text-align: center;
  padding: 24px;
  border-radius: var(--radius-lg);
  color: var(--text-muted);
  font-size: var(--fs-sm);
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

@media (max-width: 1023px) {
  .skeleton-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 639px) {
  .skeleton-grid {
    grid-template-columns: 1fr;
  }
}
</style>
