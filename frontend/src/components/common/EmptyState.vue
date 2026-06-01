<script setup lang="ts">
import { useRouter } from "vue-router";

const props = defineProps<{
  icon?: string;
  title: string;
  description?: string;
  actionLabel?: string;
  actionPath?: string;
}>();

const emit = defineEmits<{
  (e: "action"): void;
}>();

const router = useRouter();

function onAction() {
  if (props.actionPath) {
    router.push(props.actionPath);
  } else {
    emit("action");
  }
}
</script>

<template>
  <div class="empty-state">
    <div v-if="icon" class="empty-icon">{{ icon }}</div>
    <h3 class="empty-title">{{ title }}</h3>
    <p v-if="description" class="empty-desc">{{ description }}</p>
    <button
      v-if="actionLabel"
      class="empty-action"
      @click="onAction"
    >
      {{ actionLabel }}
    </button>
  </div>
</template>

<style scoped>
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 64px 24px;
  text-align: center;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.7;
}

.empty-title {
  font-size: var(--fs-lg);
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.empty-desc {
  font-size: var(--fs-sm);
  color: var(--text-muted);
  max-width: 360px;
  line-height: var(--lh-relaxed);
  margin-bottom: 20px;
}

.empty-action {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 20px;
  background: var(--accent);
  color: var(--btn-primary-text);
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
  transition: filter var(--transition-fast);
}

.empty-action:hover {
  filter: brightness(1.1);
}
</style>
