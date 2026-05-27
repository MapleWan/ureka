/* ===== Sidebar Component ===== */
function renderSidebar() {
  const currentPage = Store.get('currentPage');
  const navItems = [
    { section: 'CONTENT', items: [
      { id: 'notes', icon: Icons.notes, label: '全部笔记', badge: MOCK_NOTES.length },
      { id: 'daily', icon: Icons.calendar, label: '每日笔记' },
      { id: 'tags', icon: Icons.tag, label: '标签管理' },
      { id: 'categories', icon: Icons.folder, label: '分类目录' },
    ]},
    { section: 'DISCOVER', items: [
      { id: 'discovery', icon: Icons.lightbulb, label: '今日发现', badge: `${MOCK_NOTES.length}` },
      { id: 'graph', icon: Icons.share, label: '知识图谱' },
      { id: 'chat', icon: Icons.bot, label: 'AI 对话' },
    ]},
    { section: 'TOOLS', items: [
      { id: 'imports', icon: Icons.download, label: '导入管理' },
      { id: 'settings', icon: Icons.settings, label: '设置' },
    ]},
  ];

  let html = '';
  for (const section of navItems) {
    html += `<div class="nav-section">`;
    html += `<div class="nav-section-label">${section.section}</div>`;
    for (const item of section.items) {
      const active = currentPage === item.id ? ' active' : '';
      const badge = item.badge ? `<span class="nav-badge">${item.badge}</span>` : '';
      html += `
        <div class="nav-item${active}" data-nav="${item.id}" onclick="Router.navigate('${item.id}')">
          ${item.icon}
          <span>${item.label}</span>
          ${badge}
        </div>`;
    }
    html += `</div>`;
  }
  return html;
}

function renderSidebarFooter() {
  return `
    <button class="quick-action-btn primary" onclick="Router.navigate('editor')">
      ${Icons.plus} 新建笔记
    </button>
    <button class="quick-action-btn" onclick="Router.navigate('daily')">
      ${Icons.calendar} 今日
    </button>
  `;
}

/* ===== Header Component ===== */
function renderHeader() {
  const page = Store.get('currentPage');
  const pageTitles = {
    notes: '全部笔记', daily: '每日笔记', tags: '标签管理', categories: '分类目录',
    discovery: '发现', graph: '知识图谱', chat: 'AI 对话', imports: '导入管理',
    settings: '设置', editor: '编辑笔记',
  };
  const title = pageTitles[page] || 'ureka';

  return `
    <button class="sidebar-toggle" onclick="toggleSidebar()">${Icons.menu}</button>
    <div class="header-left">
      <span class="header-title">${title}</span>
    </div>
    <div class="header-right">
      <span class="header-kbd">Ctrl+K</span>
      <button class="header-btn theme-toggle-btn" onclick="toggleTheme()" title="切换主题">
        ${getThemeIcon()}
      </button>
      <button class="header-btn" onclick="Router.navigate('editor')" title="新建笔记">${Icons.plus}</button>
      <button class="header-btn" title="用户">${Icons.user}</button>
    </div>
  `;
}

function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const open = !Store.get('sidebarOpen');
  Store.set('sidebarOpen', open);
  sidebar.classList.toggle('open', open);
}
