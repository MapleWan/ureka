<script setup lang="ts">
defineProps<{
  clickable?: boolean;
}>();
</script>

<template>
  <div class="bg-bg-card rounded-lg shadow-md p-4 transition-base" :class="{ 'cursor-pointer hover:shadow-lg hover:-translate-y-1px': clickable }">
    <slot />
  </div>
</template>
