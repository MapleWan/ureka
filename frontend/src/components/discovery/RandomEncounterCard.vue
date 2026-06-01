<script setup lang="ts">
import type { RandomEncounterItem } from "@/types";

defineProps<{
  item: RandomEncounterItem;
}>();

defineEmits<{
  click: [];
  refresh: [];
}>();
</script>

<template>
  <div class="random-encounter-card">
    <div class="card-inner" @click="$emit('click')">
      <blockquote class="quote">
        "{{ item.quote || item.excerpt }}"
      </blockquote>
      <div class="card-footer">
        <div class="footer-left">
          <h3 class="card-title">{{ item.title }}</h3>
          <span class="forgotten-badge">已遗忘 {{ item.forgotten_days }} 天</span>
        </div>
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
      </div>
    </div>
    <button class="reroll-btn btn-ghost" @click.stop="$emit('refresh')">
      🎲 再来一页
    </button>
  </div>
</template>

<style scoped>
.random-encounter-card {
  border: 2px solid var(--color-amber-400);
  border-radius: var(--radius-xl);
  overflow: hidden;
  transition: box-shadow 0.2s;
}

.random-encounter-card:hover {
  box-shadow: 0 0 0 4px color-mix(in srgb, var(--color-amber-400) 20%, transparent);
}

.card-inner {
  padding: 32px;
  cursor: pointer;
}

.quote {
  font-size: var(--fs-2xl);
  font-family: Georgia, "Noto Serif SC", serif;
  color: var(--text-primary);
  line-height: 1.8;
  margin: 0 0 24px;
  font-style: italic;
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.footer-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.card-title {
  font-size: var(--fs-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.forgotten-badge {
  font-size: var(--fs-xs);
  font-weight: 500;
  color: var(--color-amber-700);
  background: var(--color-amber-100);
  padding: 2px 10px;
  border-radius: 999px;
}

.tag-list {
  display: flex;
  gap: 6px;
}

.tag-pill {
  font-size: var(--fs-xs);
  padding: 2px 8px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--tag-color) 15%, transparent);
  color: var(--tag-color);
  font-weight: 500;
}

.reroll-btn {
  width: 100%;
  padding: 12px;
  border: none;
  border-top: 1px solid var(--color-amber-200);
  background: var(--color-amber-50);
  color: var(--color-amber-700);
  font-size: var(--fs-base);
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.reroll-btn:hover {
  background: var(--color-amber-100);
}
</style>
