<script setup lang="ts">
import { ref, onMounted, onUnmounted } from "vue";

const props = defineProps<{
  items: { label: string; action: () => void; divider?: boolean }[];
  trigger?: "click" | "hover";
}>();

const emit = defineEmits<{
  select: [item: { label: string; action: () => void }];
}>();

const open = ref(false);
const triggerEl = ref<HTMLElement>();

function toggle() {
  open.value = !open.value;
}

function close() {
  open.value = false;
}

function onItemClick(item: { label: string; action: () => void }) {
  item.action();
  emit("select", item);
  close();
}

function onClickOutside(e: MouseEvent) {
  if (triggerEl.value && !triggerEl.value.contains(e.target as Node)) {
    close();
  }
}

onMounted(() => {
  document.addEventListener("click", onClickOutside);
});

onUnmounted(() => {
  document.removeEventListener("click", onClickOutside);
});
</script>

<template>
  <div ref="triggerEl" class="dropdown-wrapper">
    <div @click="toggle" class="dropdown-trigger">
      <slot name="trigger" />
    </div>
    <Transition name="dropdown">
      <div v-if="open" class="dropdown-menu">
        <button
          v-for="(item, i) in items"
          :key="i"
          :class="['dropdown-item', { 'dropdown-divider': item.divider }]"
          @click="onItemClick(item)"
        >
          {{ item.label }}
        </button>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.dropdown-wrapper {
  position: relative;
}

.dropdown-trigger {
  cursor: pointer;
}

.dropdown-menu {
  position: absolute;
  top: calc(100% + 4px);
  right: 0;
  min-width: 180px;
  background: var(--bg-surface);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-sm);
  box-shadow: var(--shadow-lg);
  padding: 4px;
  z-index: 50;
}

.dropdown-item {
  display: block;
  width: 100%;
  padding: 8px 12px;
  text-align: left;
  font-size: var(--fs-sm);
  color: var(--text-secondary);
  border-radius: var(--radius-xs);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.dropdown-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.dropdown-divider {
  border-top: 1px solid var(--border-subtle);
  margin-top: 4px;
  padding-top: 12px;
}

/* Transitions */
.dropdown-enter-active {
  transition: all 150ms ease;
}

.dropdown-leave-active {
  transition: all 100ms ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
