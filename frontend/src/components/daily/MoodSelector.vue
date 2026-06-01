<script setup lang="ts">
const props = defineProps<{
  modelValue: string | null;
}>();

const emit = defineEmits<{
  "update:modelValue": [value: string | null];
}>();

const moods = [
  { value: "happy", emoji: "😊", label: "开心" },
  { value: "neutral", emoji: "😐", label: "平静" },
  { value: "sad", emoji: "😢", label: "难过" },
  { value: "excited", emoji: "🎉", label: "兴奋" },
  { value: "tired", emoji: "😴", label: "疲惫" },
  { value: "anxious", emoji: "😰", label: "焦虑" },
];

function select(mood: string) {
  if (props.modelValue === mood) {
    emit("update:modelValue", null);
  } else {
    emit("update:modelValue", mood);
  }
}
</script>

<template>
  <div class="mood-selector">
    <span class="mood-label">心情</span>
    <div class="mood-buttons">
      <button
        v-for="m in moods"
        :key="m.value"
        class="mood-btn"
        :class="{ 'mood-btn--active': modelValue === m.value }"
        :title="m.label"
        @click="select(m.value)"
      >
        <span class="mood-emoji">{{ m.emoji }}</span>
        <span class="mood-name">{{ m.label }}</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.mood-selector {
  margin-bottom: 16px;
}

.mood-label {
  display: block;
  font-size: var(--fs-xs, 12px);
  font-weight: 600;
  color: var(--text-muted);
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.mood-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.mood-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 5px 10px;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-full);
  background: var(--card-bg);
  cursor: pointer;
  font-size: var(--fs-xs, 12px);
  transition: all 0.15s;
}

.mood-btn:hover {
  border-color: var(--border-default);
  background: var(--bg-hover);
}

.mood-btn--active {
  border-color: var(--accent);
  background: rgba(var(--accent-rgb, 184, 134, 11), 0.1);
}

.mood-emoji {
  font-size: 16px;
}

.mood-name {
  color: var(--text-secondary);
}

.mood-btn--active .mood-name {
  color: var(--accent);
  font-weight: 600;
}
</style>
