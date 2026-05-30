/* ===== Chat View Page ===== */
function renderChatPage(sessionId) {
  const sessions = MOCK_CHAT_SESSIONS;
  const currentSessionId = sessionId || Store.get('currentChatSession') || sessions[0].id;
  Store.set('currentChatSession', currentSessionId);

  const currentMessages = MOCK_CHAT_MESSAGES[currentSessionId] || [];

  return `
    <div class="chat-layout">
      <div class="chat-sessions">
        <div class="chat-sessions-header">
          <span style="font-weight:600;font-size:var(--fs-sm);">对话历史</span>
          <button class="btn btn-sm btn-primary" onclick="createNewChat()">
            ${Icons.plus}
          </button>
        </div>
        <div class="chat-sessions-list">
          ${sessions.map(s => `
            <div class="chat-session-item ${s.id === currentSessionId ? 'active' : ''}"
                 onclick="Router.navigate('chat/${s.id}')">
              <div style="font-weight:500;margin-bottom:2px;">${escapeHtml(s.title)}</div>
              <div style="font-size:var(--fs-xs);color:var(--text-muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${escapeHtml(s.preview)}</div>
            </div>
          `).join('')}
        </div>
      </div>
      <div class="chat-main">
        <div class="chat-messages" id="chat-messages">
          ${currentMessages.map(m => `
            <div style="display:flex;gap:12px;padding:12px 0;${m.role === 'user' ? 'flex-direction:row-reverse;' : ''}">
              <div class="chat-avatar ${m.role}">${m.role === 'user' ? 'U' : 'AI'}</div>
              <div style="max-width:70%;${m.role === 'user' ? 'background:var(--chat-user-bg);border:1px solid var(--chat-user-border);' : 'background:var(--chat-ai-bg);border:1px solid var(--chat-ai-border);'}border-radius:var(--radius-md);padding:12px 16px;">
                <div style="font-size:var(--fs-xs);font-weight:600;margin-bottom:4px;${m.role === 'user' ? 'color:var(--accent);' : 'color:var(--tag-ai-text);'}">${m.role === 'user' ? '你' : 'ureka Assistant'}</div>
                <div class="chat-text">${formatChatContent(m.content)}</div>
              </div>
            </div>
          `).join('')}
          ${currentMessages.length === 0 ? `<div class="empty-state">${Icons.bot}<h3>开始新对话</h3><p>向 ureka 知识库提问，AI 会基于你的笔记内容回答</p></div>` : ''}
        </div>
        <div class="chat-input-area">
          <div class="chat-input-bar">
            <textarea id="chat-input" rows="1" placeholder="向 ureka 提问... (基于你的知识库)" onkeydown="handleChatKey(event)"></textarea>
            <button class="btn btn-primary btn-icon" onclick="sendChatMessage()" title="发送">${Icons.send}</button>
          </div>
        </div>
      </div>
    </div>
  `;
}

function formatChatContent(text) {
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>');
}

function handleChatKey(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendChatMessage();
  }
}

function sendChatMessage() {
  const input = document.getElementById('chat-input');
  if (!input || !input.value.trim()) return;

  const text = input.value.trim();
  input.value = '';

  const sessionId = Store.get('currentChatSession');
  if (!MOCK_CHAT_MESSAGES[sessionId]) MOCK_CHAT_MESSAGES[sessionId] = [];

  MOCK_CHAT_MESSAGES[sessionId].push({ role: 'user', content: text });

  // Simulate AI response
  setTimeout(() => {
    const responses = [
      '根据你的知识库中的相关内容，这是一个很好的问题。让我基于你的笔记来回答...',
      `我查阅了你的知识库，发现 *Rust 所有权系统深入理解* 和 *设计模式：观察者模式与发布订阅* 中有一些相关概念。\n\n这些笔记提到了类似的问题。建议你重新回顾一下这些内容，它们从不同角度提供了有价值的参考。`,
      `从你的笔记中我找到了相关信息。\n\n\`\`\`\n// 相关笔记片段\n- 2024年5月 - Rust 所有权\n- 2024年3月 - 设计模式\n\`\`\`\n\n希望对你有帮助！`,
    ];
    const reply = responses[Math.floor(Math.random() * responses.length)];
    MOCK_CHAT_MESSAGES[sessionId].push({ role: 'assistant', content: reply });

    if (Store.get('currentPage') === 'chat') {
      renderPage();
    }
  }, 800 + Math.random() * 1200);

  renderPage();
}

function createNewChat() {
  const id = 'c' + (Object.keys(MOCK_CHAT_MESSAGES).length + 1);
  MOCK_CHAT_SESSIONS.push({
    id, title: '新对话', date: new Date(), preview: '开始新的知识探索...'
  });
  MOCK_CHAT_MESSAGES[id] = [];
  Router.navigate('chat/' + id);
}
