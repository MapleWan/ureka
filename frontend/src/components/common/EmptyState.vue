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
  <div class="flex flex-col items-center justify-center py-16 px-6 text-center">
    <div v-if="icon" class="text-5xl mb-4 opacity-70">{{ icon }}</div>
    <h3 class="text-lg font-600 text-text-secondary mb-1">{{ title }}</h3>
    <p v-if="description" class="text-sm text-text-muted max-w-90 line-height-relaxed mb-5">{{ description }}</p>
    <button
      v-if="actionLabel"
      class="btn-new"
      @click="onAction"
    >
      {{ actionLabel }}
    </button>
  </div>
</template>
