<script setup lang="ts">
import { ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import api from "@/utils/api";
import type { ResonateItem } from "@/types";

const route = useRoute();
const router = useRouter();
const items = ref<ResonateItem[]>([]);
const loading = ref(false);

async function fetchResonate(noteId: string) {
  loading.value = true;
  try {
    const data = await api.get<{ items: ResonateItem[]; total: number }>(
      `/discovery/resonate?note_id=${noteId}&top_k=5`
    );
    items.value = data.items;
  } catch {
    items.value = [];
  } finally {
    loading.value = false;
  }
}

// Watch for route param changes
watch(
  () => route.params.id,
  (newId) => {
    if (newId && newId !== "new") {
      fetchResonate(newId as string);
    } else {
      items.value = [];
    }
  },
  { immediate: true }
);
</script>

<template>
  <div class="resonate-panel">
    <h4 class="panel-title">💡 灵感共振</h4>

    <div v-if="loading" class="loading-text">加载中...</div>

    <div v-else-if="items.length === 0" class="empty-text">
      暂无相关推荐
    </div>

    <div v-else class="resonate-list">
      <div
        v-for="item in items"
        :key="item.id"
        class="resonate-item"
        @click="router.push(`/notes/${item.id}`)"
      >
        <div class="item-title">{{ item.title }}</div>
        <div class="item-meta">
          <span class="similarity">
            关联度 {{ (item.similarity_score * 100).toFixed(0) }}%
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.resonate-panel {
  /* Inherits from panel-section */
}

.panel-title {
  font-size: var(--fs-xs);
  font-weight: 600;
  color: var(--text-secondary);
  margin: 0 0 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.loading-text,
.empty-text {
  font-size: var(--fs-xs);
  color: var(--text-muted);
  padding: 4px 0;
}

.resonate-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.resonate-item {
  padding: 8px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background 0.15s;
}

.resonate-item:hover {
  background: var(--bg-hover);
}

.item-title {
  font-size: var(--fs-xs);
  font-weight: 500;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-meta {
  margin-top: 2px;
}

.similarity {
  font-size: 11px;
  color: var(--color-amber-600);
}
</style>
