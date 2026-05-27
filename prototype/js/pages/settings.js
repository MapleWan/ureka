/* ===== Settings Page ===== */
function renderSettingsPage() {
  const tab = Store.get('settingsTab') || 'profile';

  const tabs = [
    { id: 'profile', icon: Icons.user, label: '个人资料' },
    { id: 'ai', icon: Icons.bot, label: 'AI 设置' },
    { id: 'appearance', icon: Icons.sun, label: '外观' },
    { id: 'storage', icon: Icons.folder, label: '存储' },
    { id: 'api-keys', icon: Icons.code, label: 'API Keys' },
  ];

  return `
    <div class="settings-layout">
      <div class="settings-nav">
        ${tabs.map(t => `
          <div class="settings-nav-item ${tab === t.id ? 'active' : ''}" onclick="Store.set('settingsTab','${t.id}');renderPage()">
            ${t.icon}
            <span>${t.label}</span>
          </div>
        `).join('')}
      </div>
      <div class="settings-content" id="settings-content">
        ${renderSettingsTab(tab)}
      </div>
    </div>
  `;
}

function renderSettingsTab(tab) {
  switch (tab) {
    case 'profile':
      return `
        <div class="settings-group">
          <div class="settings-group-title">个人资料</div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">用户名</div>
              <div class="settings-row-desc">你的唯一标识</div>
            </div>
            <input class="input" value="maplewan" style="width:200px;" />
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">邮箱</div>
              <div class="settings-row-desc">用于通知和找回密码</div>
            </div>
            <input class="input" value="maplewan@example.com" style="width:200px;" />
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">简介</div>
              <div class="settings-row-desc">一段简短的自我介绍</div>
            </div>
            <input class="input" value="开发者 & 知识工作者" style="width:200px;" />
          </div>
        </div>
      `;

    case 'ai':
      return `
        <div class="settings-group">
          <div class="settings-group-title">AI 模型配置</div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">AI 提供商</div>
              <div class="settings-row-desc">选择 AI 服务提供商</div>
            </div>
            <select class="select" style="width:200px;">
              <option>OpenAI</option>
              <option>Ollama (本地)</option>
              <option>自定义 API</option>
            </select>
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">Chat 模型</div>
              <div class="settings-row-desc">用于对话和总结</div>
            </div>
            <select class="select" style="width:200px;">
              <option>gpt-4o-mini</option>
              <option>gpt-4o</option>
              <option>llama3.1</option>
            </select>
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">Embedding 模型</div>
              <div class="settings-row-desc">用于语义搜索和发现</div>
            </div>
            <select class="select" style="width:200px;">
              <option>text-embedding-3-small</option>
              <option>text-embedding-3-large</option>
              <option>nomic-embed-text</option>
            </select>
          </div>
        </div>
        <div class="settings-group">
          <div class="settings-group-title">发现引擎</div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">每日发现推送</div>
              <div class="settings-row-desc">每天自动生成发现卡片</div>
            </div>
            <div class="toggle on"></div>
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">时间衰减系数 λ</div>
              <div class="settings-row-desc">默认 0.05，约 20 天半衰期</div>
            </div>
            <input class="input" value="0.05" style="width:80px;" />
          </div>
        </div>
      `;

    case 'appearance':
      return `
        <div class="settings-group">
          <div class="settings-group-title">主题</div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">暗色模式</div>
              <div class="settings-row-desc">降低眼部疲劳，适合长时间编码</div>
            </div>
            <div class="toggle on"></div>
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">语言</div>
            </div>
            <select class="select" style="width:200px;">
              <option>简体中文</option>
              <option>English</option>
            </select>
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">字体大小</div>
            </div>
            <select class="select" style="width:200px;">
              <option>小 (14px)</option>
              <option selected>默认 (16px)</option>
              <option>大 (18px)</option>
            </select>
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">编辑器字体</div>
            </div>
            <select class="select" style="width:200px;">
              <option>JetBrains Mono</option>
              <option>Fira Code</option>
              <option>Cascadia Code</option>
            </select>
          </div>
        </div>
      `;

    case 'storage':
      return `
        <div class="settings-group">
          <div class="settings-group-title">存储统计</div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">笔记数量</div>
            </div>
            <span style="color:var(--accent);font-weight:600;">${MOCK_NOTES.length}</span>
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">总字数</div>
            </div>
            <span style="color:var(--accent);">${MOCK_NOTES.reduce((s, n) => s + n.wordCount, 0).toLocaleString()}</span>
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">标签数</div>
            </div>
            <span style="color:var(--accent);">${MOCK_TAGS.length}</span>
          </div>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">存储路径</div>
              <div class="settings-row-desc">Markdown 文件 + 附件</div>
            </div>
            <span style="color:var(--text-secondary);font-family:var(--font-mono);font-size:var(--fs-xs);">/data/notes/</span>
          </div>
        </div>
      `;

    case 'api-keys':
      return `
        <div class="settings-group">
          <div class="settings-group-title">API Keys</div>
          <p style="font-size:var(--fs-sm);color:var(--text-muted);margin-bottom:16px;">API Key 用于 CLI 工具和第三方集成认证。创建后仅显示一次，请妥善保管。</p>
          <div class="settings-row">
            <div>
              <div class="settings-row-label">MacBook CLI</div>
              <div class="settings-row-desc">创建于 2024-05-20 · 上次使用 2 小时前</div>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
              <code style="background:var(--bg-secondary);padding:4px 8px;border-radius:var(--radius-xs);font-size:var(--fs-xs);">uk_Ab3xK9m••••</code>
              <button class="btn btn-sm btn-danger">吊销</button>
            </div>
          </div>
          <button class="btn btn-primary btn-sm" style="margin-top:12px;" onclick="generateApiKey()">${Icons.plus} 生成新 Key</button>
        </div>
      `;

    default:
      return '';
  }
}

function generateApiKey() {
  const key = 'uk_' + Array.from({length: 40}, () => Math.random().toString(36)[2]).join('').substring(0, 48);
  showToast('API Key 已生成！请复制保存，关闭后无法再次查看', 'success');
}
