<script setup lang="ts">
import { ref, onMounted, watch, nextTick } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useChatStore } from "@/stores/chat";
import { useAuthStore } from "@/stores/auth";
import ChatBubble from "@/components/chat/ChatBubble.vue";
import MessageInput from "@/components/chat/MessageInput.vue";
import NotePreviewModal from "@/components/chat/NotePreviewModal.vue";

const route = useRoute();
const router = useRouter();
const store = useChatStore();
const auth = useAuthStore();

const messagesContainer = ref<HTMLElement | null>(null);
const showSessionList = ref(false);
const previewNoteId = ref<string | null>(null);
const showPreview = ref(false);
const isMobile = ref(window.innerWidth < 640);

function handlePreview(noteId: string) {
  previewNoteId.value = noteId;
  showPreview.value = true;
}

onMounted(async () => {
  window.addEventListener("resize", () => {
    isMobile.value = window.innerWidth < 640;
  });

  await store.fetchSessions();

  const sessionId = route.params.sessionId as string | undefined;
  if (sessionId && auth.accessToken) {
    store.switchSession(sessionId, auth.accessToken);
  }
});

watch(
  () => [store.messages.length, store.streaming.content],
  async () => {
    await nextTick();
    if (messagesContainer.value) {
      const el = messagesContainer.value;
      const nearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 100;
      if (nearBottom || store.isStreaming) {
        el.scrollTop = el.scrollHeight;
      }
    }
  },
  { deep: true }
);

async function handleNewSession() {
  if (store.isStreaming) return;
  const id = await store.createSession();
  if (id && auth.accessToken) {
    store.switchSession(id, auth.accessToken);
    router.replace(`/chat/${id}`);
    showSessionList.value = false;
  }
}

function handleSelectSession(sessionId: string) {
  store.switchSession(sessionId, auth.accessToken!);
  router.replace(`/chat/${sessionId}`);
  showSessionList.value = false;
}

function handleDeleteSession(sessionId: string) {
  store.deleteSession(sessionId);
}

function handleSendMessage(content: string) {
  if (!store.currentSessionId) return;
  store.sendMessage(content);
}

function handleLoadMore() {
  if (!store.currentSessionId || store.loadingMessages) return;
  if (store.messages.length < store.messagesTotal) {
    store.fetchMessages(store.currentSessionId!, Math.ceil(store.messages.length / 50) + 1);
  }
}
</script>

<template>
  <div class="chat-view">
    <!-- Session sidebar -->
    <aside class="session-sidebar" :class="{ visible: !isMobile || showSessionList }">
      <div class="sidebar-header">
        <button v-if="isMobile" class="sidebar-close-btn" @click="showSessionList = false" aria-label="返回对话">
          <svg viewBox="0 0 16 16" fill="none" class="back-icon"><path d="M10 3L5 8l5 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
        </button>
        <h3>对话</h3>
        <button class="new-session-btn" :disabled="store.isStreaming" @click="handleNewSession">
          <svg viewBox="0 0 16 16" fill="none" class="plus-icon"><path d="M8 3v10M3 8h10" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
          新建
        </button>
      </div>

      <div v-if="store.loadingSessions" class="sidebar-status">加载中…</div>
      <div v-else-if="store.sessions.length === 0" class="sidebar-status">开始与你的知识库对话</div>

      <div v-else class="session-list">
        <div
          v-for="s in store.sessions"
          :key="s.id"
          class="session-item"
          :class="{ active: s.id === store.currentSessionId }"
          @click="handleSelectSession(s.id)"
        >
          <div class="session-info">
            <span class="session-title">{{ s.title }}</span>
            <span class="session-time">{{ new Date(s.updated_at).toLocaleDateString('zh-CN') }}</span>
          </div>
          <button class="session-delete" @click.stop="handleDeleteSession(s.id)" aria-label="删除对话">
            <svg viewBox="0 0 16 16" fill="none" class="trash-icon"><path d="M3 4h10l-1 10H4L3 4zM6 4V2h4v2" stroke="currentColor" stroke-width="1.2"/></svg>
          </button>
        </div>
      </div>
    </aside>

    <!-- Chat main -->
    <main class="chat-main" :class="{ hidden: isMobile && showSessionList }">
      <!-- Mobile back to session list -->
      <button
        v-if="isMobile"
        class="mobile-back-btn"
        @click="showSessionList = true"
      >
        <svg viewBox="0 0 16 16" fill="none" class="back-icon"><path d="M10 3L5 8l5 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
        对话列表
      </button>

      <!-- Empty -->
      <div v-if="!store.currentSessionId" class="chat-empty">
        <svg viewBox="0 0 48 48" fill="none" class="empty-icon-svg">
          <circle cx="24" cy="24" r="20" stroke="var(--color-amber-400)" stroke-width="1.5" stroke-dasharray="4 4" />
          <path d="M16 22a8 8 0 0 1 16 0" stroke="var(--color-amber-500)" stroke-width="1.5" stroke-linecap="round" />
          <circle cx="18" cy="19" r="1.5" fill="var(--color-amber-500)" />
          <circle cx="30" cy="19" r="1.5" fill="var(--color-amber-500)" />
          <path d="M14 30c3 4 7 4 10 4s7 0 10-4" stroke="var(--color-amber-500)" stroke-width="1.5" stroke-linecap="round" />
        </svg>
        <h2>向知识库提问</h2>
        <p>AI 会检索你的笔记内容来回答问题</p>
        <button class="start-btn" @click="handleNewSession">开始新对话</button>
      </div>

      <template v-else>
        <!-- Messages -->
        <div
          ref="messagesContainer"
          class="messages-container"
          @scroll="(e) => { const t = e.target as HTMLElement; if (t.scrollTop < 50) handleLoadMore(); }"
        >
          <div v-if="store.loadingMessages" class="loading-indicator">加载历史消息…</div>

          <ChatBubble
            v-for="msg in store.messages"
            :key="msg.id"
            :message="msg"
            :username="auth.user?.username || 'U'"
            @preview="handlePreview"
          />

          <!-- Streaming -->
          <div v-if="store.isStreaming" class="chat-bubble assistant">
            <div class="avatar avatar-bot" aria-label="ureka AI">
              <svg viewBox="0 0 24 24" fill="none" class="bot-icon">
                <path d="M12 2l2.4 7.2L22 12l-7.6 2.8L12 22l-2.4-7.2L2 12l7.6-2.8L12 2z" fill="currentColor" opacity="0.3"/>
                <path d="M12 5l1.6 4.8L18 12l-4.4 1.2L12 18l-1.6-4.8L6 12l4.4-1.2L12 5z" fill="currentColor"/>
              </svg>
            </div>
            <div class="bubble-body">
              <div class="bubble-content streaming-content">
                <span v-if="!store.streaming.content" class="typing-dots">
                  <span class="dot" /><span class="dot" /><span class="dot" />
                </span>
                <span v-else class="streaming-text">{{ store.streaming.content }}<span class="cursor">|</span></span>
              </div>
            </div>
          </div>
        </div>

        <!-- Input -->
        <MessageInput :disabled="store.isStreaming" @send="handleSendMessage" />
      </template>
    </main>

    <NotePreviewModal
      :note-id="previewNoteId"
      :visible="showPreview"
      @close="showPreview = false"
    />
  </div>
</template>

<style scoped>
.chat-view {
  display: flex;
  height: calc(100vh - var(--header-height, 56px));
  overflow: hidden;
  background: var(--bg-root);
}

/* ── Mobile back button ── */
.mobile-back-btn {
  display: none;
}

/* ── Session sidebar ── */
.session-sidebar {
  width: 260px;
  flex-shrink: 0;
  border-right: 1px solid var(--border-subtle);
  display: flex;
  flex-direction: column;
  background: var(--bg-surface);
}

.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border-subtle);
}

.sidebar-header h3 {
  margin: 0;
  font-size: var(--fs-base);
  font-weight: 600;
  color: var(--text-primary);
}

.new-session-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 5px 12px;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--text-secondary);
  font-size: var(--fs-xs);
  font-weight: 500;
  font-family: inherit;
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s;
}

.new-session-btn:hover:not(:disabled) {
  background: var(--bg-hover);
  border-color: var(--border-color);
}

.new-session-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.sidebar-close-btn {
  display: none;
  background: none;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  padding: 4px;
  margin-right: 8px;
  border-radius: var(--radius-sm);
}

.sidebar-close-btn .back-icon {
  width: 18px;
  height: 18px;
}

.plus-icon {
  width: 14px;
  height: 14px;
}

.sidebar-status {
  padding: 24px 16px;
  text-align: center;
  color: var(--text-muted);
  font-size: var(--fs-sm);
}

.session-list {
  flex: 1;
  overflow-y: auto;
}

.session-item {
  display: flex;
  align-items: center;
  padding: 14px 16px;
  cursor: pointer;
  border-bottom: 1px solid var(--border-subtle);
  transition: background 0.12s;
  user-select: none;
  -webkit-tap-highlight-color: transparent;
}

.session-item:hover {
  background: var(--bg-hover);
}

.session-item.active {
  background: var(--accent-soft, rgba(10,114,239,0.08));
  border-left: 3px solid var(--accent);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
}

.session-item.active .session-title {
  font-weight: 600;
  color: var(--accent);
}

.session-info {
  flex: 1;
  min-width: 0;
}

.session-title {
  display: block;
  font-size: var(--fs-sm);
  font-weight: 500;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-time {
  font-size: 11px;
  color: var(--text-muted);
}

.session-delete {
  opacity: 0;
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  color: var(--text-muted);
  border-radius: var(--radius-xs);
  transition: opacity 0.12s, background 0.12s;
}

.session-item:hover .session-delete {
  opacity: 0.5;
}

.session-delete:hover {
  opacity: 1 !important;
  background: var(--bg-hover);
  color: var(--color-red-500);
}

.trash-icon {
  width: 14px;
  height: 14px;
}

/* ── Chat main ── */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: var(--bg-root);
}

/* ── Empty state ── */
.chat-empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  color: var(--text-muted);
  padding: 48px 24px;
}

.empty-icon-svg {
  width: 64px;
  height: 64px;
  margin-bottom: 8px;
}

.chat-empty h2 {
  font-size: var(--fs-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.chat-empty p {
  margin: 0 0 8px;
  font-size: var(--fs-sm);
  color: var(--text-muted);
}

.start-btn {
  margin-top: 8px;
  padding: 8px 24px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
  transition: filter 0.15s;
}

.start-btn:hover {
  filter: brightness(1.1);
}

/* ── Messages container ── */
.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.loading-indicator {
  text-align: center;
  font-size: var(--fs-xs);
  color: var(--text-muted);
  padding: 8px;
}

/* ── Streaming inline styles ── */
.chat-bubble.assistant {
  display: flex;
  gap: 10px;
  max-width: 85%;
  align-self: flex-start;
}

/* Duplicated from ChatBubble for the streaming bubble (which isn't a ChatBubble component) */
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

.avatar-bot {
  color: #fff;
  background: #d97706;
  box-shadow: 0 2px 8px rgba(217, 119, 6, 0.35);
}

.bot-icon {
  width: 18px;
  height: 18px;
}

.bubble-body {
  min-width: 0;
}

.bubble-content {
  padding: 10px 14px;
  border-radius: var(--radius-lg);
  font-size: var(--fs-sm);
  line-height: 1.65;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-bottom-left-radius: 4px;
  color: var(--text-primary);
}

.streaming-content {
  min-height: 36px;
}

.typing-dots {
  display: inline-flex;
  gap: 5px;
  padding: 2px 0;
}

.typing-dots .dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-amber-400);
  animation: dot-pulse 1.4s infinite;
}

.typing-dots .dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dots .dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes dot-pulse {
  0%, 60%, 100% { transform: scale(0.7); opacity: 0.3; }
  30% { transform: scale(1.2); opacity: 1; }
}

.streaming-text {
  white-space: pre-wrap;
  word-break: break-word;
}

.cursor {
  color: var(--color-amber-500);
  animation: cursor-blink 1s step-end infinite;
}

@keyframes cursor-blink {
  50% { opacity: 0; }
}

/* ── Responsive ── */
@media (max-width: 639px) {
  .mobile-back-btn {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 10px 16px;
    background: var(--bg-surface);
    border: none;
    border-bottom: 1px solid var(--border-subtle);
    color: var(--text-secondary);
    font-size: var(--fs-sm);
    font-family: inherit;
    cursor: pointer;
    flex-shrink: 0;
  }

  .back-icon {
    width: 14px;
    height: 14px;
  }

  .sidebar-close-btn { display: flex; }

  .session-sidebar {
    position: fixed;
    inset: 0;
    z-index: 20;
    width: 100%;
  }

  .session-sidebar:not(.visible) {
    display: none;
  }

  .chat-main.hidden {
    display: none;
  }

  .chat-view { padding: 0 8px; }
  .messages-container { padding: 16px 12px; }
  .chat-bubble { max-width: 90%; }
}
</style>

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
