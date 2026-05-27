/* ===== Notes List Page ===== */
function renderNotesPage() {
  const filter = Store.get('noteFilter') || 'all';
  const sort = Store.get('noteSort') || 'updated';

  let notes = [...MOCK_NOTES];
  if (filter === 'pinned') notes = notes.filter(n => n.isPinned);
  if (sort === 'created') notes.sort((a, b) => b.createdAt - a.createdAt);
  else if (sort === 'title') notes.sort((a, b) => a.title.localeCompare(b.title));
  else notes.sort((a, b) => b.updatedAt - a.updatedAt);

  const pinnedNotes = notes.filter(n => n.isPinned);
  const unpinnedNotes = notes.filter(n => !n.isPinned);
  if (sort === 'updated' || sort === 'created') {
    notes = [...pinnedNotes, ...unpinnedNotes];
  }

  return `
    <div class="notes-toolbar" style="display:flex;align-items:center;gap:16px;margin-bottom:24px;flex-wrap:wrap;">
      <div style="display:flex;gap:4px;">
        <button class="btn btn-sm ${filter === 'all' ? 'btn-primary' : 'btn-ghost'}" onclick="Store.set('noteFilter','all');renderPage()">全部</button>
        <button class="btn btn-sm ${filter === 'pinned' ? 'btn-primary' : 'btn-ghost'}" onclick="Store.set('noteFilter','pinned');renderPage()">已置顶</button>
      </div>
      <select class="select" onchange="Store.set('noteSort',this.value);renderPage()" style="margin-left:auto;">
        <option value="updated" ${sort === 'updated' ? 'selected' : ''}>最近更新</option>
        <option value="created" ${sort === 'created' ? 'selected' : ''}>创建时间</option>
        <option value="title" ${sort === 'title' ? 'selected' : ''}>标题排序</option>
      </select>
      <button class="btn btn-primary btn-sm" onclick="Router.navigate('editor')">
        ${Icons.plus} 新建笔记
      </button>
    </div>
    <div class="notes-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;">
      ${notes.map(note => renderNoteCard(note)).join('')}
    </div>
  `;
}

function renderNoteCard(note) {
  return `
    <div class="card note-card clickable" onclick="Router.navigate('editor/'+note.id)">
      <div class="note-card-header">
        <span class="note-card-title">${note.isPinned ? Icons.pin + ' ' : ''}${escapeHtml(note.title)}</span>
      </div>
      <p class="note-card-excerpt">${escapeHtml(note.excerpt)}</p>
      <div class="note-card-tags">
        ${note.tags.map(t => `<span class="tag">${t}</span>`).join('')}
      </div>
      <div class="note-card-meta">
        <span>${formatDate(note.updatedAt)}</span>
        <span>·</span>
        <span>${note.wordCount.toLocaleString()} 字</span>
      </div>
    </div>
  `;
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}
