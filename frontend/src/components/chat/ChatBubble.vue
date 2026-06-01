<script setup lang="ts">
import type { ChatMessage } from "@/types";

defineProps<{
  message: ChatMessage;
  username?: string;
}>();

const emit = defineEmits<{
  preview: [noteId: string];
}>();
</script>

<template>
  <div class="chat-bubble" :class="message.role">
    <!-- Bot avatar -->
    <div v-if="message.role === 'assistant'" class="avatar avatar-bot" aria-label="ureka AI">
      <svg viewBox="0 0 24 24" fill="none" class="bot-icon">
        <!-- Sparkle/crystal shape representing AI knowledge discovery -->
        <path
          d="M12 2l2.4 7.2L22 12l-7.6 2.8L12 22l-2.4-7.2L2 12l7.6-2.8L12 2z"
          fill="currentColor"
          opacity="0.3"
        />
        <path
          d="M12 5l1.6 4.8L18 12l-4.4 1.2L12 18l-1.6-4.8L6 12l4.4-1.2L12 5z"
          fill="currentColor"
        />
      </svg>
    </div>

    <div class="bubble-body">
      <div class="bubble-content">
        <div class="message-text" v-html="message.content.replace(/\n/g, '<br>')" />

        <div v-if="message.references && message.references.length > 0" class="references">
          <div class="ref-label">
            <svg viewBox="0 0 16 16" fill="none" class="ref-icon">
              <path d="M3 2h7l4 4v9H3V2z" stroke="currentColor" stroke-width="1.2" />
              <path d="M10 2v4h4" stroke="currentColor" stroke-width="1.2" />
            </svg>
            参考笔记
          </div>
          <button
            v-for="ref in message.references"
            :key="ref.note_id"
            class="ref-pill"
            @click="emit('preview', ref.note_id)"
          >
            {{ ref.title }}
          </button>
        </div>
      </div>
      <div class="bubble-time">
        {{ new Date(message.created_at).toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" }) }}
      </div>
    </div>

    <!-- User avatar -->
    <div v-if="message.role === 'user'" class="avatar avatar-user" :aria-label="username">
      {{ username?.charAt(0).toUpperCase() || 'U' }}
    </div>
  </div>
</template>

<style scoped>
.chat-bubble {
  display: flex;
  gap: 10px;
  max-width: 85%;
}

.chat-bubble.user {
  align-self: flex-end;
  /* flex-direction: row-reverse; */
}

.chat-bubble.assistant {
  align-self: flex-start;
}

/* ── Avatar shared ── */
.avatar {
  width: 34px;
  height: 34px;
  border-radius: var(--radius-full);
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 2px;
}

/* ── Bot avatar: theme-aware ── */
.avatar-bot {
  color: #fff;
  background: #d97706;
  box-shadow: 0 2px 8px rgba(217, 119, 6, 0.35);
}

.bot-icon {
  width: 18px;
  height: 18px;
}

/* ── User avatar ── */
.avatar-user {
  background: var(--accent);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  line-height: 1;
}

/* ── Bubble body ── */
.bubble-body {
  min-width: 0;
}

.bubble-content {
  padding: 10px 14px;
  border-radius: var(--radius-lg);
  font-size: var(--fs-sm);
  line-height: 1.65;
}

.user .bubble-content {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-bottom-right-radius: 4px;
  color: var(--text-primary);
}

.assistant .bubble-content {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-bottom-left-radius: 4px;
  color: var(--text-primary);
}

.message-text {
  white-space: pre-wrap;
  word-break: break-word;
}

/* ── References ── */
.references {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid var(--border-subtle);
}

.ref-label {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: var(--fs-xs);
  color: var(--text-muted);
  margin-bottom: 6px;
}

.ref-icon {
  width: 14px;
  height: 14px;
  color: var(--text-muted);
}

.ref-pill {
  display: inline-block;
  margin: 2px 4px;
  padding: 3px 10px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--color-amber-500) 12%, transparent);
  color: var(--color-amber-600);
  font-size: var(--fs-xs);
  font-weight: 500;
  border: none;
  cursor: pointer;
  font-family: inherit;
  transition: background 0.15s, color 0.15s;
}

.ref-pill:hover {
  background: color-mix(in srgb, var(--color-amber-500) 25%, transparent);
}

/* ── Timestamp ── */
.bubble-time {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 4px;
  padding: 0 4px;
}
</style>

<!-- 非 scoped：根据主题切换机器人头像背景 -->
<style>
html[data-theme="light"] .avatar-bot {
  background: #9ca3af;
  box-shadow: 0 2px 8px rgba(156, 163, 175, 0.35);
}

html[data-theme="dark"] .avatar-bot {
  background: #6b7280;
  box-shadow: 0 2px 8px rgba(107, 114, 128, 0.35);
}
</style>
