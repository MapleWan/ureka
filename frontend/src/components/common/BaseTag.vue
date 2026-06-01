<script setup lang="ts">
defineProps<{
  variant?: "normal" | "ai";
  clickable?: boolean;
}>();
</script>

<template>
  <span :class="[`tag-${variant === 'ai' ? 'ai' : 'pill'}`, { 'cursor-pointer hover:brightness-95': clickable }]">
    <slot />
  </span>
</template>
