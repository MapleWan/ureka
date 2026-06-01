## Phase 1: 基础设施增强

- [x] 1.1 **扩充 uno.config.ts shortcuts**
  - 新增 `btn-new`（accent 背景 + icon + text 的创建按钮）
  - 新增 `btn-icon`（header 图标按钮模式：36px 方形、hover 背景、居中）
  - 新增 `input-base`（基础输入框：背景、边框、圆角、内边距、focus 环）
  - 新增 `input-search`（搜索输入框：含左侧图标占位）
  - 新增 `filter-group`（筛选按钮组容器：flex + 背景 + 圆角 + 内边距）
  - 新增 `filter-btn`（筛选按钮：透明背景、过渡动画）
  - 新增 `filter-btn-active`（激活筛选按钮：卡片背景 + 阴影 + 文字色）
  - 新增 `select-base`（基础下拉选择框样式）
  - 验证：`npx unocss` 无报错，生成的 CSS 包含所有新 shortcuts

- [x] 1.2 **检查 UnoCSS 断点预设与项目断点一致性**
  - 确认 `presetUno()` 默认断点：`sm: 640px`、`md: 768px`、`lg: 1024px`
  - 项目断点：Mobile < 640px、Tablet 640-1024px
  - 对应关系：`sm:` = Tablet 及以上（≥640px），`lg:` = Desktop 及以上（≥1024px）
  - 不需要自定义断点，默认即匹配

- [x] 1.3 **精简 useResponsive composable 职责**
  - 保留 `isMobile`、`isTablet`、`isDesktop` ref 和 breakpoint 常量
  - 添加代码注释标明：此 composable 仅用于 JS 行为逻辑（Sidebar overlay 状态、路由切换操作等），显示/隐藏类样式应使用 UnoCSS 响应式变体
  - 不改动任何逻辑，仅补充注释

## Phase 2: Layout 组件迁移

- [x] 2.1 **AppLayout.vue — 响应式迁移**
  - Sidebar overlay 遮罩层：保留 `v-if="isMobile && sidebarOpen"`（这是行为状态，非纯显示逻辑）
  - Sidebar 容器：`v-if="!isMobile || sidebarOpen"` → 改为始终渲染，通过 `class` 控制显示隐藏（但 sidebar 的行为逻辑需要保留 v-if，因为移动端 sidebar 需要 overlay 模式）→ **此条不变，v-if 为行为逻辑**
  - content-area padding：移除 `.content-mobile` / `.content-tablet` 动态 class，改用 UnoCSS：`class="content-area px-4 sm:px-5 lg:px-6"`
  - scoped CSS 精简：移除 padding 相关样式，保留过渡动画样式（overlay-fade、sidebar-slide、page-fade）

- [x] 2.2 **AppHeader.vue — 响应式迁移**
  - 汉堡按钮：`v-if="isMobile"` → `class="header-btn hamburger sm:hidden"`
  - 搜索框紧凑模式：移除 `search-box--compact` 动态 class，改用 `class="search-box sm:min-w-240px"`
  - 搜索图标：移除 `search-icon--btn` 动态 class 和条件 `@click`，改用 `class="search-icon sm:cursor-default cursor-pointer"` + 始终绑定 `@click="searchStore.openOverlay()"`
  - 搜索输入框：`v-if="!isMobile"` → `class="search-input hidden sm:block"`
  - 快捷键提示：`v-if="!isMobile"` → `class="search-kbd hidden sm:inline-flex"`
  - 移除 `import { useResponsive }` 和 `const { isMobile } = useResponsive()`（搜索框相关不再需要）
  - scoped CSS 精简：移除 `.search-box--compact`、`.search-icon--btn`、响应式相关样式

- [x] 2.3 **SidebarNav.vue — 样式迁移**
  - 将所有可迁移的 scoped CSS 转为 UnoCSS 原子类 + shortcuts
  - `.sidebar-base` → `class="sidebar-base w-[var(--sidebar-width)] min-w-[var(--sidebar-width)] h-screen flex flex-col z-10 bg-sidebar border-r-1 border-sidebar-border transition-transform transition-slow"`
  - `.sidebar-brand` → 使用原子类
  - `.sidebar-search` / `.sidebar-search-input` → 使用 `input-search` shortcut
  - `.nav-item` → 使用已存在的 `nav-item` shortcut
  - `.nav-item-active` → 使用已存在的 `nav-item-active` shortcut
  - `.sidebar-footer` / `.quick-action-btn` → 使用原子类 + `btn-ghost` / `btn-primary` shortcuts
  - scoped CSS 保留量预计：~30 行（从 ~160 行减少）

- [x] 2.4 **Layout 组件验收**
  - `npm run dev` 启动，在浏览器中验证：
    - 桌面端（>1024px）：sidebar 正常显示，header 搜索框完整显示
    - 平板端（640-1024px）：sidebar 正常显示，header 搜索框完整显示
    - 移动端（<640px）：sidebar 隐藏，汉堡按钮可见，搜索框仅显示图标
    - Sidebar overlay 唤起/关闭动画正常
    - 亮色/暗色主题切换正常

## Phase 3: 基础通用组件迁移

- [x] 3.1 **BaseButton.vue — 使用 btn-* shortcuts**
  - 模板中使用 `btn-primary` / `btn-secondary` / `btn-ghost` shortcuts
  - scoped CSS 中移除重复的按钮样式定义

- [x] 3.2 **BaseCard.vue — 使用 card-surface shortcut**
  - 模板中使用 `card-surface` shortcut
  - scoped CSS 精简

- [x] 3.3 **BaseInput.vue — 使用 input-base shortcut**
  - 模板中使用 `input-base` shortcut
  - scoped CSS 精简

- [x] 3.4 **BaseTag.vue — 使用 tag-pill shortcut**
  - 模板中使用 `tag-pill` shortcut
  - scoped CSS 精简

- [x] 3.5 **BaseModal.vue — 原子类迁移**
  - overlay、面板容器、标题、内容区等使用 UnoCSS 原子类
  - 保留 Vue Transition 动画样式在 scoped CSS 中

- [x] 3.6 **BaseDropdown.vue — 原子类迁移**
  - 触发器、下拉菜单、菜单项使用原子类
  - 保留 Transition 动画样式

- [x] 3.7 **Pagination.vue — 原子类迁移**
  - 分页容器、按钮使用原子类

- [x] 3.8 **SkeletonCard.vue / SkeletonLine.vue — 原子类迁移**
  - 骨架占位元素使用原子类
  - 保留 `@keyframes` shimmer 动画在 scoped CSS 中
  - 注意：SkeletonCard 中的响应式 grid 已使用 `@media`，可直接换为 UnoCSS 变体

- [x] 3.9 **EmptyState.vue — 原子类迁移**
  - 居中容器、图标、标题、描述文字使用原子类

- [x] 3.10 **基础组件验收**
  - 确保所有基础组件在亮色/暗色主题下视觉效果与改造前一致
  - 确保按钮 hover/active/focus 状态正常
  - 确保 Modal/Dropdown 动画过渡正常

## Phase 4: 业务页面组件迁移

- [x] 4.1 **NoteListView.vue — 响应式 grid + shortcuts**
  - `.note-grid`：`@media` 三列/双列/单列 → `class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4"`
  - `.list-title`：使用 UnoCSS 原子类
  - `.btn-new`：使用 `btn-new` shortcut
  - `.filter-group` / `.filter-btn` / `.filter-btn--active`：使用 `filter-*` shortcuts
  - `.sort-select`：使用 `select-base` shortcut
  - `.active-filter` / `.clear-filter-btn`：使用原子类
  - scoped CSS 保留量预计：~40 行（从 ~190 行减少）

- [x] 4.2 **NoteEditorView.vue — 响应式迁移**
  - `@media (max-width: 1023px)` → UnoCSS 响应式变体（注意 UnoCSS 默认使用 min-width，需要确认 max-width 实现方式或用 `lt-` 前缀）
  - `@media (max-width: 639px)` → 同上
  - `.editor-page`、`.editor-card`、`.editor-title` 等 → 原子类
  - `showSidePanel` 的 watch 逻辑保留（这是 JS 行为）
  - scoped CSS 保留量预计：~100 行（从 ~350+ 行减少，编辑器有大量 :deep() 和复杂布局）

- [x] 4.3 **NoteCard.vue — shortcuts 迁移**
  - 卡片容器使用 `card-surface` shortcut
  - 标签使用 `tag-pill` shortcut
  - scoped CSS 大量精简

- [x] 4.4 **其他页面组件迁移**
  - DailyNoteView.vue
  - SearchResultView.vue
  - DiscoveryWallView.vue
  - GraphView.vue
  - ChatView.vue
  - CategoryManagerView.vue
  - TagManagerView.vue
  - SettingsView.vue
  - ImportManagerView.vue
  - LoginView.vue
  - RegisterView.vue
  - NotFoundView.vue
  - MarkdownPreview.vue（注意保留 `:deep()` 样式 + 将 `@media` 换为 UnoCSS 变体）
  - AttachmentList.vue
  - MoodSelector.vue
  - DateNavigator.vue
  - GlobalSearchBar.vue

- [x] 4.5 **业务页面验收**
  - 逐页在桌面/平板/移动端三个断点下检查视觉效果
  - 确认所有交互功能正常（筛选、排序、分页、搜索、编辑、保存等）
  - 确认暗色/亮色主题切换正常
  - 确认编辑器全屏模式正常

## Phase 5: 收尾

- [x] 5.1 **全局搜索残留**
  - 搜索项目中是否还有 `v-if="isMobile"` 用于显示/隐藏的用法
  - 搜索项目中是否还有重复的按钮/输入框样式定义（可替换为 shortcuts 的）
  - 将合理的 JS 行为逻辑保留，将样式相关的迁移到 UnoCSS

- [x] 5.2 **构建验证**
  - `npm run build` 确保 TypeScript 类型检查通过
  - 确认构建产物中 CSS 体积相比改造前有减少
  - 确认所有页面在生产模式下视觉效果正常

- [x] 5.3 **useResponsive 导入清理**
  - 检查所有 `import { useResponsive }` 的组件
  - 确认每个导入都有合理的 JS 行为逻辑用途（非纯样式控制）
  - 完全无使用的组件中移除导入
