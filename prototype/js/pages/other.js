/* ===== Tags & Categories Pages ===== */
function renderTagsPage() {
  return `
    <div style="max-width:600px;">
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:24px;">
        <span style="font-size:var(--fs-xl);font-weight:600;">标签管理</span>
        <input class="input" placeholder="新建标签..." style="flex:1;max-width:240px;" />
        <button class="btn btn-primary btn-sm">${Icons.plus} 添加</button>
      </div>
      <div class="card" style="padding:20px;">
        ${MOCK_TAGS.map(t => `
          <div class="settings-row" style="align-items:center;">
            <div style="display:flex;align-items:center;gap:10px;">
              <span class="tag">${t.name}</span>
              <span style="font-size:var(--fs-xs);color:var(--text-muted);">
                ${MOCK_NOTES.filter(n => n.tags.includes(t.name)).length} 篇笔记
              </span>
            </div>
            <button class="btn btn-sm btn-ghost" style="color:var(--error);">${Icons.trash}</button>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

function renderCategoriesPage() {
  return `
    <div style="max-width:600px;">
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:24px;">
        <span style="font-size:var(--fs-xl);font-weight:600;">分类目录</span>
        <input class="input" placeholder="新建分类..." style="flex:1;max-width:240px;" />
        <button class="btn btn-primary btn-sm">${Icons.plus} 添加</button>
      </div>
      <div class="card" style="padding:20px;">
        ${MOCK_CATEGORIES.map((c, i) => `
          <div style="margin-bottom:${i < MOCK_CATEGORIES.length - 1 ? '12' : '0'}px;">
            <div class="settings-row" style="align-items:center;">
              <div style="display:flex;align-items:center;gap:8px;font-weight:500;">
                ${Icons.folder} ${escapeHtml(c.name)}
                <span style="font-size:var(--fs-xs);color:var(--text-muted);">${c.children.length} 个子分类</span>
              </div>
              <div style="display:flex;gap:4px;">
                <button class="btn btn-sm btn-ghost">${Icons.pencil}</button>
                <button class="btn btn-sm btn-ghost" style="color:var(--error);">${Icons.trash}</button>
              </div>
            </div>
            ${c.children.length > 0 ? `
              <div style="padding-left:24px;margin-top:4px;">
                ${c.children.map(ch => `
                  <div style="display:flex;align-items:center;gap:6px;padding:4px 0;font-size:var(--fs-sm);color:var(--text-secondary);">
                    <span style="width:6px;height:6px;border-radius:50%;background:var(--text-muted);"></span>
                    ${escapeHtml(ch)}
                  </div>
                `).join('')}
              </div>
            ` : ''}
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

function renderImportsPage() {
  return `
    <div style="max-width:600px;">
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:24px;">
        <span style="font-size:var(--fs-xl);font-weight:600;">导入管理</span>
      </div>
      <div class="card" style="padding:20px;margin-bottom:16px;">
        <div class="settings-group-title">导入网页</div>
        <div style="display:flex;gap:8px;">
          <input class="input" placeholder="https://example.com/article" style="flex:1;" />
          <button class="btn btn-primary btn-sm">导入</button>
        </div>
      </div>
      <div class="card" style="padding:20px;margin-bottom:16px;">
        <div class="settings-group-title">RSS 订阅源</div>
        <div style="display:flex;gap:8px;margin-bottom:12px;">
          <input class="input" placeholder="https://example.com/feed.xml" style="flex:1;" />
          <button class="btn btn-primary btn-sm">添加</button>
        </div>
        <div style="font-size:var(--fs-sm);color:var(--text-muted);">暂无 RSS 订阅源</div>
      </div>
      <div class="card" style="padding:20px;">
        <div class="settings-group-title">导入历史</div>
        <div class="empty-state" style="padding:40px 20px;">
          ${Icons.download}
          <h3>暂无导入记录</h3>
          <p>通过网页 URL 或 RSS 源自动导入外部内容</p>
        </div>
      </div>
    </div>
  `;
}
