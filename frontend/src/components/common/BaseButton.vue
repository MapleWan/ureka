<script setup lang="ts">
defineProps<{
  variant?: "primary" | "secondary" | "ghost";
  disabled?: boolean;
}>();

const emit = defineEmits<{
  click: [e: MouseEvent];
}>();
</script>

<template>
  <button
    :class="[
      `btn-${variant || 'primary'}`,
      { 'opacity-50 cursor-not-allowed': disabled },
    ]"
    :disabled="disabled"
    @click="emit('click', $event)"
  >
    <slot />
  </button>
</template>
