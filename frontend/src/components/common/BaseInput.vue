<script setup lang="ts">
defineProps<{
  label?: string;
  placeholder?: string;
  error?: string;
  disabled?: boolean;
  modelValue?: string;
}>();

const emit = defineEmits<{
  "update:modelValue": [value: string];
}>();
</script>

<template>
  <div class="flex flex-col gap-1">
    <label v-if="label" class="text-sm font-500 text-text-secondary">{{ label }}</label>
    <input
      :value="modelValue"
      :placeholder="placeholder"
      :disabled="disabled"
      :class="['input-base', { 'border-error': error }]"
      @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    />
    <span v-if="error" class="text-xs text-error">{{ error }}</span>
  </div>
</template>
