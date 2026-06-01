import { defineStore } from "pinia";
import { ref, computed } from "vue";
import api from "@/utils/api";
import type { ChatSession, ChatMessage, ChatReference } from "@/types";

interface StreamingState {
  content: string;
  references: ChatReference[];
  isStreaming: boolean;
}

export const useChatStore = defineStore("chat", () => {
  const sessions = ref<ChatSession[]>([]);
  const currentSessionId = ref<string | null>(null);
  const messages = ref<ChatMessage[]>([]);
  const streaming = ref<StreamingState>({
    content: "",
    references: [],
    isStreaming: false,
  });
  const ws = ref<WebSocket | null>(null);
  const wsReconnectAttempts = ref(0);
  const maxReconnectAttempts = 5;
  const loadingSessions = ref(false);
  const loadingMessages = ref(false);
  const messagesTotal = ref(0);

  const isStreaming = computed(() => streaming.value.isStreaming);

  // ── Sessions ──────────────────────────────────────────────────────────

  async function fetchSessions() {
    loadingSessions.value = true;
    try {
      const data = await api.get<{ items: ChatSession[]; total: number }>(
        "/chat/sessions"
      );
      sessions.value = data.items;
    } catch {
      sessions.value = [];
    } finally {
      loadingSessions.value = false;
    }
  }

  async function createSession(): Promise<string | null> {
    try {
      const data = await api.post<ChatSession>("/chat/sessions", {
        title: "新对话",
      });
      sessions.value.unshift(data);
      return data.id;
    } catch {
      return null;
    }
  }

  async function deleteSession(sessionId: string) {
    try {
      await api.delete(`/chat/sessions/${sessionId}`);
      sessions.value = sessions.value.filter((s) => s.id !== sessionId);
      if (currentSessionId.value === sessionId) {
        currentSessionId.value = null;
        messages.value = [];
      }
    } catch {
      // ignore
    }
  }

  // ── Messages ──────────────────────────────────────────────────────────

  async function fetchMessages(
    sessionId: string,
    page = 1,
    pageSize = 50
  ): Promise<void> {
    loadingMessages.value = true;
    try {
      const data = await api.get<{
        items: ChatMessage[];
        total: number;
        page: number;
        page_size: number;
      }>(`/chat/sessions/${sessionId}/messages`, {
        page: String(page),
        page_size: String(pageSize),
      });
      if (page === 1) {
        messages.value = data.items;
      } else {
        // Prepend older messages
        messages.value = [...data.items, ...messages.value];
      }
      messagesTotal.value = data.total;
    } catch {
      messages.value = [];
    } finally {
      loadingMessages.value = false;
    }
  }

  // ── WebSocket ─────────────────────────────────────────────────────────

  function connectWebSocket(sessionId: string, token: string) {
    disconnectWebSocket();

    if (!token) {
      console.error("[Chat] 无法连接 WebSocket：缺少 access token");
      return;
    }

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const host = window.location.host;
    const url = `${protocol}//${host}/api/v1/chat/sessions/${sessionId}/stream?token=${encodeURIComponent(token)}`;

    const socket = new WebSocket(url);
    ws.value = socket;

    socket.onopen = () => {
      wsReconnectAttempts.value = 0;
      console.log("[Chat] WebSocket 已连接");
    };

    socket.onclose = (event) => {
      console.log("[Chat] WebSocket 断开:", event.code, event.reason);
      if (wsReconnectAttempts.value < maxReconnectAttempts) {
        wsReconnectAttempts.value++;
        setTimeout(() => connectWebSocket(sessionId, token), 1000 * wsReconnectAttempts.value);
      }
    };

    socket.onerror = (event) => {
      console.error("[Chat] WebSocket 错误:", event);
    };
  }

  function disconnectWebSocket() {
    if (ws.value) {
      ws.value.onclose = null;
      ws.value.close();
      ws.value = null;
    }
  }

  function sendMessage(content: string): boolean {
    if (!ws.value || ws.value.readyState !== WebSocket.OPEN) {
      console.error("[Chat] WebSocket 未连接，无法发送消息");
      // Add error message to chat
      const errorMsg: ChatMessage = {
        id: `temp-err-${Date.now()}`,
        session_id: currentSessionId.value || "",
        role: "assistant",
        content: "❌ 连接未建立，请刷新页面后重试",
        references: null,
        token_count: 0,
        created_at: new Date().toISOString(),
      };
      messages.value.push(errorMsg);
      return false;
    }

    // Add user message to UI
    const userMsg: ChatMessage = {
      id: `temp-${Date.now()}`,
      session_id: currentSessionId.value || "",
      role: "user",
      content,
      references: null,
      token_count: 0,
      created_at: new Date().toISOString(),
    };
    messages.value.push(userMsg);

    // Start streaming
    streaming.value = { content: "", references: [], isStreaming: true };

    // Set up message handler
    ws.value.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "token") {
          streaming.value.content += data.content;
        } else if (data.type === "done") {
          // Finalize AI message
          const aiMsg: ChatMessage = {
            id: `temp-ai-${Date.now()}`,
            session_id: currentSessionId.value || "",
            role: "assistant",
            content: streaming.value.content,
            references: data.references || [],
            token_count: 0,
            created_at: new Date().toISOString(),
          };
          messages.value.push(aiMsg);
          streaming.value = { content: "", references: [], isStreaming: false };

          // Refresh sessions to get updated title
          fetchSessions();
        } else if (data.type === "error") {
          streaming.value.isStreaming = false;
          // Add error message
          const errorMsg: ChatMessage = {
            id: `temp-err-${Date.now()}`,
            session_id: currentSessionId.value || "",
            role: "assistant",
            content: `❌ ${data.message}`,
            references: null,
            token_count: 0,
            created_at: new Date().toISOString(),
          };
          messages.value.push(errorMsg);
        }
      } catch {
        // ignore parse errors
      }
    };

    ws.value.send(JSON.stringify({ content }));
  }

  function switchSession(sessionId: string, token: string) {
    currentSessionId.value = sessionId;
    messages.value = [];
    streaming.value = { content: "", references: [], isStreaming: false };
    connectWebSocket(sessionId, token);
    fetchMessages(sessionId);
  }

  return {
    sessions,
    currentSessionId,
    messages,
    streaming,
    isStreaming,
    loadingSessions,
    loadingMessages,
    messagesTotal,
    fetchSessions,
    createSession,
    deleteSession,
    fetchMessages,
    connectWebSocket,
    disconnectWebSocket,
    sendMessage,
    switchSession,
  };
});
