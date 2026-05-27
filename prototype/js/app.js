/* ===== Main Application ===== */

/* Theme Management */
function getTheme() {
  return document.documentElement.getAttribute('data-theme') || 'dark';
}

function setTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('ureka-theme', theme);
}

function toggleTheme() {
  const next = getTheme() === 'dark' ? 'light' : 'dark';
  setTheme(next);
  updateThemeIcon();
}

function getThemeIcon() {
  return getTheme() === 'dark' ? Icons.moon : Icons.sun;
}

function updateThemeIcon() {
  const btn = document.querySelector('.theme-toggle-btn');
  if (btn) btn.innerHTML = getThemeIcon();
}

function initTheme() {
  const saved = localStorage.getItem('ureka-theme');
  setTheme(saved || 'light');
}

function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transition = 'opacity 200ms';
    setTimeout(() => toast.remove(), 200);
  }, 3000);
}

/* Page router mapping */
function renderPage() {
  const page = Store.get('currentPage');
  const contentArea = document.getElementById('content-area');
  const headerEl = document.getElementById('app-header');

  if (headerEl) headerEl.innerHTML = renderHeader();

  // Update active nav item in sidebar
  document.querySelectorAll('.nav-item').forEach(el => {
    el.classList.toggle('active', el.dataset.nav === page);
  });

  let html = '';

  switch (page) {
    case 'notes':
      html = renderNotesPage();
      document.title = '全部笔记 — ureka';
      break;
    case 'editor':
      const noteId = Store.get('currentNoteId');
      html = renderEditorPage(noteId);
      document.title = (noteId ? '编辑' : '新建') + '笔记 — ureka';
      break;
    case 'discovery':
      html = renderDiscoveryPage();
      document.title = '发现 — ureka';
      break;
    case 'graph':
      html = renderGraphPage();
      document.title = '知识图谱 — ureka';
      // Init canvas after render
      setTimeout(initGraph, 50);
      break;
    case 'chat':
      html = renderChatPage(Store.get('currentChatSession'));
      document.title = 'AI 对话 — ureka';
      break;
    case 'daily':
      html = renderDailyPage();
      document.title = '每日笔记 — ureka';
      break;
    case 'settings':
      html = renderSettingsPage();
      document.title = '设置 — ureka';
      break;
    case 'tags':
      html = renderTagsPage();
      document.title = '标签管理 — ureka';
      break;
    case 'categories':
      html = renderCategoriesPage();
      document.title = '分类目录 — ureka';
      break;
    case 'imports':
      html = renderImportsPage();
      document.title = '导入管理 — ureka';
      break;
    default:
      html = renderNotesPage();
      document.title = 'ureka — 发现式个人知识库';
  }

  if (contentArea) contentArea.innerHTML = html;

  // Scroll to top
  contentArea?.scrollTo(0, 0);
}

/* Router setup */
function setupRouter() {
  Router.register('notes', (params) => {
    Store.set('currentPage', 'notes');
    Store.set('currentNoteId', null);
    renderPage();
  });

  Router.register('editor', (params) => {
    Store.set('currentPage', 'editor');
    Store.set('currentNoteId', params.rest[0] || null);
    renderPage();
  });

  Router.register('discovery', () => {
    Store.set('currentPage', 'discovery');
    renderPage();
  });

  Router.register('graph', () => {
    Store.set('currentPage', 'graph');
    renderPage();
  });

  Router.register('chat', (params) => {
    Store.set('currentPage', 'chat');
    Store.set('currentChatSession', params.rest[0] || null);
    renderPage();
  });

  Router.register('daily', () => {
    Store.set('currentPage', 'daily');
    renderPage();
  });

  Router.register('settings', () => {
    Store.set('currentPage', 'settings');
    renderPage();
  });

  Router.register('tags', () => {
    Store.set('currentPage', 'tags');
    renderPage();
  });

  Router.register('categories', () => {
    Store.set('currentPage', 'categories');
    renderPage();
  });

  Router.register('imports', () => {
    Store.set('currentPage', 'imports');
    renderPage();
  });
}

/* Initialize app */
function initApp() {
  initTheme();
  Store.init();
  setupRouter();
  Router.init();

  // Render sidebar
  const sidebarNav = document.getElementById('sidebar-nav');
  const sidebarFooter = document.getElementById('sidebar-footer');
  if (sidebarNav) sidebarNav.innerHTML = renderSidebar();
  if (sidebarFooter) sidebarFooter.innerHTML = renderSidebarFooter();

  // Global keyboard shortcut for search
  document.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
      e.preventDefault();
      const searchInput = document.getElementById('sidebar-search-input');
      if (searchInput) searchInput.focus();
    }
  });

  // Sidebar search filter
  document.getElementById('sidebar-search-input')?.addEventListener('input', (e) => {
    const query = e.target.value.toLowerCase();
    document.querySelectorAll('.nav-item').forEach(el => {
      const text = el.textContent.toLowerCase();
      el.style.display = query && !text.includes(query) ? 'none' : '';
    });
  });

  // Click outside sidebar to close on mobile
  document.addEventListener('click', (e) => {
    const sidebar = document.getElementById('sidebar');
    if (Store.get('sidebarOpen') && !sidebar.contains(e.target) && !e.target.closest('.sidebar-toggle')) {
      Store.set('sidebarOpen', false);
      sidebar.classList.remove('open');
    }
  });

  // Store listener to sync sidebar nav active state
  Store.on('currentPage', () => {
    const sidebarNav = document.getElementById('sidebar-nav');
    if (sidebarNav) sidebarNav.innerHTML = renderSidebar();
  });
}

// Boot
document.addEventListener('DOMContentLoaded', initApp);
