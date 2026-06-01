<script setup lang="ts">
import { ref, watch } from "vue";
import { useRouter } from "vue-router";
import api from "@/utils/api";
import MarkdownPreview from "@/components/note/MarkdownPreview.vue";
import type { Note } from "@/types";

const props = defineProps<{
  noteId: string | null;
  visible: boolean;
}>();

const emit = defineEmits<{
  close: [];
}>();

const router = useRouter();
const note = ref<Note | null>(null);
const loading = ref(false);

watch(
  () => [props.noteId, props.visible] as const,
  async ([id, vis]) => {
    if (id && vis) {
      loading.value = true;
      try {
        note.value = await api.get<Note>(`/notes/${id}`);
      } catch {
        note.value = null;
      } finally {
        loading.value = false;
      }
    } else if (!vis) {
      note.value = null;
    }
  }
);

function close() {
  emit("close");
}
</script>

<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="visible" class="modal-overlay" @click.self="close">
        <div class="modal-panel">
          <!-- Loading -->
          <div v-if="loading" class="modal-loading">
            <div class="pulse-dots">
              <span class="dot" /><span class="dot" /><span class="dot" />
            </div>
          </div>

          <!-- Error / Not found -->
          <div v-else-if="!note" class="modal-error">
            <svg viewBox="0 0 24 24" fill="none" class="error-icon"><circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5"/><path d="M12 8v4M12 16h0" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
            <p>笔记不存在或无法访问</p>
            <button class="form-btn" @click="close">关闭</button>
          </div>

          <!-- Note content -->
          <template v-else>
            <div class="modal-header">
              <div class="header-left">
                <h3 class="note-title">{{ note.title }}</h3>
                <div class="note-meta">
                  <span>{{ note.word_count }} 字</span>
                  <span class="meta-divider">·</span>
                  <span>{{ new Date(note.updated_at).toLocaleDateString("zh-CN") }}</span>
                </div>
              </div>
              <button class="close-btn" @click="close" aria-label="关闭">
                <svg viewBox="0 0 16 16" fill="none" class="close-icon"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
              </button>
            </div>

            <div class="modal-body">
              <MarkdownPreview :content="note.content" />
            </div>

            <div class="modal-footer">
              <div class="tag-list">
                <span
                  v-for="tag in note.tags"
                  :key="tag.id"
                  class="tag-pill"
                  :style="{ '--tag-color': tag.color || 'var(--color-amber-500)' }"
                >
                  {{ tag.name }}
                </span>
              </div>
              <div class="footer-actions">
                <button class="form-btn form-btn--secondary" @click="close">关闭</button>
                <button
                  class="form-btn"
                  @click="router.push(`/notes/${note.id}`); close()"
                >
                  打开完整笔记 →
                </button>
              </div>
            </div>
          </template>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 200;
}

.modal-panel {
  background: var(--bg-surface);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  width: 680px;
  max-width: calc(100vw - 48px);
  max-height: 80vh;
  display: flex;
  flex-direction: column;
}

.modal-loading {
  display: flex;
  justify-content: center;
  padding: 48px;
}

.pulse-dots {
  display: flex;
  gap: 8px;
}

.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--color-amber-500);
  animation: pulse-dot 1.4s infinite;
}

.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes pulse-dot {
  0%, 60%, 100% { transform: scale(0.8); opacity: 0.4; }
  30% { transform: scale(1.3); opacity: 1; }
}

.modal-error {
  text-align: center;
  padding: 48px 24px;
  color: var(--text-muted);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.error-icon {
  width: 36px;
  height: 36px;
  color: var(--text-muted);
}

.modal-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding: 24px 28px 16px;
  border-bottom: 1px solid var(--border-subtle);
  flex-shrink: 0;
}

.header-left {
  min-width: 0;
}

.note-title {
  font-size: var(--fs-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.note-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 6px;
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.meta-divider {
  color: var(--border-default);
}

.close-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  background: none;
  color: var(--text-muted);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
}

.close-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.close-icon {
  width: 16px;
  height: 16px;
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px 28px;
}

.note-content {
  font-size: var(--fs-sm);
  line-height: 1.8;
  color: var(--text-primary);
  max-height: 400px;
  overflow-y: auto;
}

.modal-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 28px;
  border-top: 1px solid var(--border-subtle);
  flex-shrink: 0;
}

.tag-list {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.tag-pill {
  font-size: var(--fs-xs);
  padding: 2px 8px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--tag-color) 12%, transparent);
  color: var(--tag-color);
  font-weight: 500;
}

.footer-actions {
  display: flex;
  gap: 8px;
}

.form-btn {
  padding: 7px 18px;
  background: var(--accent);
  color: var(--btn-primary-text);
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
}

.form-btn--secondary {
  background: var(--bg-hover);
  color: var(--text-secondary);
  border: 1px solid var(--border-default);
}

/* transition */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 200ms ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}
</style>
