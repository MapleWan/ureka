<script setup lang="ts">
import { computed } from "vue";
import { useKeyboardShortcuts } from "@/composables/useKeyboardShortcuts";

const props = defineProps<{
  visible: boolean;
}>();

const emit = defineEmits<{
  (e: "close"): void;
}>();

const { shortcuts } = useKeyboardShortcuts();

// 按 category 分组
const grouped = computed(() => {
  const map: Record<string, typeof shortcuts.value> = {};
  for (const s of shortcuts.value) {
    if (!map[s.category]) map[s.category] = [];
    map[s.category].push(s);
  }
  return map;
});

function formatKey(s: (typeof shortcuts.value)[0]): string {
  const parts: string[] = [];
  if (s.ctrl || s.meta) parts.push("Ctrl");
  if (s.shift) parts.push("Shift");
  parts.push(s.key.length === 1 ? s.key.toUpperCase() : s.key);
  return parts.join(" + ");
}

function onOverlayClick() {
  emit("close");
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === "Escape") {
    emit("close");
  }
}
</script>

<template>
  <Teleport to="body">
    <Transition name="panel-fade">
      <div
        v-if="visible"
        class="shortcut-overlay"
        @click.self="onOverlayClick"
        @keydown="onKeydown"
      >
        <div class="shortcut-panel" @click.stop>
          <div class="panel-header">
            <h2 class="panel-title">Keyboard Shortcuts</h2>
            <button class="panel-close" @click="emit('close')" aria-label="Close">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>

          <div class="panel-body">
            <div
              v-for="(items, category) in grouped"
              :key="category"
              class="shortcut-group"
            >
              <h3 class="group-title">{{ category }}</h3>
              <div v-for="s in items" :key="s.key + s.description" class="shortcut-row">
                <kbd class="shortcut-key">{{ formatKey(s) }}</kbd>
                <span class="shortcut-desc">{{ s.description }}</span>
              </div>
            </div>
          </div>

          <div class="panel-footer">
            <span>Press <kbd class="footer-kbd">?</kbd> to toggle · <kbd class="footer-kbd">Esc</kbd> to close</span>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.shortcut-overlay {
  position: fixed;
  inset: 0;
  background: var(--overlay-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.shortcut-panel {
  background: var(--bg-surface);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  width: 560px;
  max-width: calc(100vw - 48px);
  max-height: 80vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px 16px;
  border-bottom: 1px solid var(--border-subtle);
}

.panel-title {
  font-size: var(--fs-xl);
  font-weight: 600;
  color: var(--text-primary);
}

.panel-close {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.panel-close:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.panel-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.shortcut-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.group-title {
  font-size: var(--fs-xs);
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 4px;
}

.shortcut-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 12px;
  border-radius: var(--radius-sm);
  transition: background var(--transition-fast);
}

.shortcut-row:hover {
  background: var(--bg-hover);
}

.shortcut-key {
  padding: 3px 10px;
  background: var(--bg-hover);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-xs);
  font-size: var(--fs-xs);
  font-weight: 600;
  color: var(--text-secondary);
  font-family: var(--font-mono);
}

.shortcut-desc {
  font-size: var(--fs-sm);
  color: var(--text-secondary);
  font-weight: 500;
}

.panel-footer {
  padding: 12px 24px;
  border-top: 1px solid var(--border-subtle);
  text-align: center;
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.footer-kbd {
  padding: 1px 6px;
  background: var(--bg-hover);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-xs);
  font-size: 11px;
  font-family: var(--font-mono);
  color: var(--text-muted);
}

/* ─── Transition ─── */
.panel-fade-enter-active,
.panel-fade-leave-active {
  transition: opacity 180ms ease;
}
.panel-fade-enter-active .shortcut-panel,
.panel-fade-leave-active .shortcut-panel {
  transition: transform 180ms ease, opacity 180ms ease;
}
.panel-fade-enter-from,
.panel-fade-leave-to {
  opacity: 0;
}
.panel-fade-enter-from .shortcut-panel {
  transform: scale(0.96) translateY(8px);
  opacity: 0;
}
.panel-fade-leave-to .shortcut-panel {
  transform: scale(0.96) translateY(8px);
  opacity: 0;
}
</style>
