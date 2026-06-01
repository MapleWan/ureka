<script setup lang="ts">
import { ref } from "vue";

defineProps<{
  disabled?: boolean;
}>();

const emit = defineEmits<{
  send: [content: string];
}>();

const text = ref("");

function handleSend() {
  const content = text.value.trim();
  if (!content) return;
  emit("send", content);
  text.value = "";
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    handleSend();
  }
}
</script>

<template>
  <div class="message-input-wrapper">
    <div class="message-input-container">
      <textarea
        v-model="text"
        class="message-textarea"
        :disabled="disabled"
        placeholder="输入消息… Enter 发送 / Shift+Enter 换行"
        rows="1"
        maxlength="10000"
        @keydown="handleKeydown"
        @input="(e) => {
          const el = e.target as HTMLTextAreaElement;
          el.style.height = 'auto';
          el.style.height = Math.min(el.scrollHeight, 120) + 'px';
        }"
      />
      <button
        class="send-btn"
        :disabled="disabled || !text.trim()"
        @click="handleSend"
        aria-label="发送消息"
      >
        <svg v-if="disabled" class="spinner" viewBox="0 0 16 16" fill="none">
          <circle cx="8" cy="8" r="6" stroke="currentColor" stroke-width="1.5" stroke-dasharray="28" stroke-dashoffset="8" />
        </svg>
        <svg v-else viewBox="0 0 16 16" fill="none" class="send-icon">
          <path d="M2 8l12-6-6 12-2-6-4-0z" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round" />
        </svg>
      </button>
    </div>
  </div>
</template>

<style scoped>
.message-input-wrapper {
  padding: 12px 20px;
  border-top: 1px solid var(--border-subtle);
  background: var(--bg-surface);
}

.message-input-container {
  display: flex;
  gap: 10px;
  align-items: flex-end;
}

.message-textarea {
  flex: 1;
  resize: none;
  min-height: 38px;
  max-height: 120px;
  padding: 8px 12px;
  font-size: var(--fs-sm);
  line-height: 1.5;
  font-family: inherit;
  background: var(--bg-root);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  outline: none;
  transition: border-color 0.15s;
}

.message-textarea:focus {
  border-color: var(--color-amber-400);
}

.message-textarea::placeholder {
  color: var(--text-muted);
}

.message-textarea:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.send-btn {
  flex-shrink: 0;
  width: 38px;
  height: 38px;
  border-radius: var(--radius-md);
  border: none;
  background: var(--accent);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: filter 0.15s, opacity 0.15s;
}

.send-btn:hover:not(:disabled) {
  filter: brightness(1.1);
}

.send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.send-icon {
  width: 16px;
  height: 16px;
}

.spinner {
  width: 16px;
  height: 16px;
  animation: spin 1.2s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
