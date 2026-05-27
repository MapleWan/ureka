/* ===== Note Editor Page ===== */
function renderEditorPage(noteId) {
  let note = noteId ? MOCK_NOTES.find(n => n.id === noteId) : null;
  if (!note && noteId) {
    return `<div class="empty-state"><h3>笔记不存在</h3><p>该笔记可能已被删除</p><button class="btn btn-primary" onclick="Router.navigate('notes')">返回笔记列表</button></div>`;
  }

  const title = note ? note.title : '';
  const content = note ? note.content : '';
  const tags = note ? note.tags : [];
  const isNew = !note;

  return `
    <div style="display:grid;grid-template-columns:1fr 280px;gap:24px;align-items:start;">
      <div class="editor-main">
        <input class="input" placeholder="笔记标题..." value="${escapeHtml(title)}" style="width:100%;font-size:var(--fs-2xl);font-weight:600;padding:12px 16px;margin-bottom:16px;background:transparent;border:1px solid var(--border-subtle);border-radius:var(--radius-md);" />
        <div class="toolbar">
          <button class="toolbar-btn" title="标题">${Icons.heading}</button>
          <button class="toolbar-btn" title="粗体">${Icons.bold}</button>
          <button class="toolbar-btn" title="斜体">${Icons.italic}</button>
          <button class="toolbar-btn" title="代码">${Icons.code}</button>
          <div class="toolbar-separator"></div>
          <button class="toolbar-btn" title="链接">${Icons.link}</button>
          <button class="toolbar-btn" title="图片">${Icons.image}</button>
          <button class="toolbar-btn" title="列表">${Icons.list}</button>
        </div>
        <div class="editor-container">
          <textarea class="editor-textarea" id="editor-textarea" placeholder="开始写点什么... 支持 Markdown 语法">${escapeHtml(content)}</textarea>
        </div>
        <div style="display:flex;gap:8px;margin-top:16px;justify-content:flex-end;">
          ${!isNew ? `<button class="btn btn-ghost" onclick="if(confirm('确定删除这条笔记？')){showToast('笔记已删除','success');Router.navigate('notes')}">${Icons.trash} 删除</button>` : ''}
          <button class="btn btn-secondary" onclick="Router.navigate('notes')">取消</button>
          <button class="btn btn-primary" onclick="showToast('笔记${isNew ? '创建' : '保存'}成功','success');Router.navigate('notes')">${Icons.save} ${isNew ? '创建' : '保存'}</button>
        </div>
      </div>

      <div class="meta-panel" style="background:var(--bg-surface);border:1px solid var(--border-subtle);border-radius:var(--radius-lg);padding:20px 24px;box-shadow:var(--shadow-sm);">
        <div class="meta-field">
          <label>标签</label>
          <input class="input" placeholder="输入标签，回车添加" value="${tags.join(', ')}" />
        </div>
        <div class="meta-field">
          <label>分类</label>
          <select class="select" style="width:100%">
            <option>未分类</option>
            ${MOCK_CATEGORIES.map(c => `<option>${c.name}</option>`).join('')}
          </select>
        </div>
        <div class="meta-field">
          <label>置顶</label>
          <div class="toggle${note && note.isPinned ? ' on' : ''}" onclick="this.classList.toggle('on')"></div>
        </div>
        <hr style="border:none;border-top:1px solid var(--border-subtle);margin:8px 0;" />
        <div class="meta-field">
          <label style="display:flex;align-items:center;gap:6px;">${Icons.lightbulb} 灵感共振</label>
          <p style="font-size:var(--fs-xs);color:var(--text-muted);line-height:1.6;">
            ${note ? `基于当前内容，推荐 ${Math.floor(Math.random()*3)+1} 篇相关笔记` : '创建笔记后将自动推荐相关内容'}
          </p>
          ${note ? renderRelatedNotes(note) : ''}
        </div>
        <div class="meta-field">
          <label style="display:flex;align-items:center;gap:6px;">${Icons.link} 反向链接</label>
          <p style="font-size:var(--fs-xs);color:var(--text-muted);">暂无反向链接</p>
        </div>
      </div>
    </div>
  `;
}

function renderRelatedNotes(currentNote) {
  const related = MOCK_NOTES.filter(n => n.id !== currentNote.id).slice(0, 2);
  return related.map(n => `
    <div class="card note-card clickable" style="padding:10px;font-size:var(--fs-xs);" onclick="Router.navigate('editor/${n.id}')">
      <div style="font-weight:500;margin-bottom:4px;">${escapeHtml(n.title)}</div>
      <div style="color:var(--text-muted);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;">${escapeHtml(n.excerpt)}</div>
    </div>
  `).join('');
}
