<script setup lang="ts">
import type { RediscoverItem } from "@/types";

defineProps<{
  item: RediscoverItem;
}>();

defineEmits<{
  click: [];
}>();
</script>

<template>
  <div class="rediscover-card card-surface" @click="$emit('click')">
    <div class="amber-accent" />
    <div class="card-body">
      <div class="card-header">
        <h3 class="card-title">{{ item.title }}</h3>
        <span class="forgotten-badge">已遗忘 {{ item.forgotten_days }} 天</span>
      </div>
      <p class="card-excerpt">{{ item.excerpt }}</p>
      <div class="card-footer">
        <div class="tag-list">
          <span
            v-for="tag in item.tags"
            :key="tag.id"
            class="tag-pill"
            :style="{ '--tag-color': tag.color || 'var(--color-amber-500)' }"
          >
            {{ tag.name }}
          </span>
        </div>
        <div class="card-meta">
          <span class="reason-tag">{{ item.reason }}</span>
          <span class="score">相关度 {{ (item.score * 100).toFixed(0) }}%</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.rediscover-card {
  display: flex;
  border-radius: var(--radius-lg);
  overflow: hidden;
  cursor: pointer;
  transition: box-shadow 0.2s, transform 0.2s;
}

.rediscover-card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.amber-accent {
  width: 4px;
  flex-shrink: 0;
  background: var(--color-amber-500);
}

.card-body {
  padding: 16px 20px;
  flex: 1;
  min-width: 0;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.card-title {
  font-size: var(--fs-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.forgotten-badge {
  font-size: var(--fs-xs);
  font-weight: 500;
  color: var(--color-amber-700);
  background: var(--color-amber-100);
  padding: 2px 10px;
  border-radius: 999px;
  flex-shrink: 0;
}

.card-excerpt {
  color: var(--text-secondary);
  font-size: var(--fs-sm);
  margin: 0 0 12px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.tag-list {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.tag-pill {
  font-size: var(--fs-xs);
  padding: 2px 8px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--tag-color) 15%, transparent);
  color: var(--tag-color);
  font-weight: 500;
}

.card-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.reason-tag {
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.score {
  font-size: var(--fs-xs);
  color: var(--color-amber-600);
  font-weight: 500;
}
</style>
