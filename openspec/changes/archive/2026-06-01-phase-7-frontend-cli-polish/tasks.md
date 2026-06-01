## 1. 基础设施 — 主题系统

- [x] 1.1 创建 `composables/useTheme.ts`，封装主题读取、切换（light/dark/auto）、localStorage 持久化、`matchMedia` 监听
- [x] 1.2 在 `App.vue` 的 `onMounted` 中初始化主题（读取 localStorage，应用 `data-theme`，注册 `matchMedia` change 监听）
- [x] 1.3 修改 `AppHeader.vue` 主题切换按钮：支持三态循环（light→dark→auto→light），图标随模式变化（☀️/🌙/🔄）
- [x] 1.4 审查并补全 `:root[data-theme="dark"]` 下所有 CSS Token 变量值，确保暗色模式下 `--shadow-*` 可见、`--bg-*` 层次分明

## 2. 基础设施 — Toast 系统重构

- [x] 2.1 创建 `stores/toast.ts` Pinia store，管理 toast 消息队列（add/remove、自动过期）
- [x] 2.2 创建 `composables/useToast.ts`，暴露 `toast.info()` / `.success()` / `.warning()` / `.error()` 便捷方法
- [x] 2.3 重构 `BaseToast.vue`：从 toast store 读取消息列表，移除 `window.__ureka_toast` 全局变量
- [x] 2.4 在 `App.vue` 中挂载 `BaseToast` 组件
- [x] 2.5 搜索全项目替换 `window.__ureka_toast` 调用为 `useToast()` composable

## 3. 基础设施 — 响应式系统

- [x] 3.1 创建 `composables/useResponsive.ts`，提供 `isMobile` / `isTablet` / `isDesktop` 响应式 ref，监听 `window resize`
- [x] 3.2 修改 `AppLayout.vue`：Mobile 下 Sidebar 默认隐藏，添加汉堡菜单按钮和遮罩层逻辑
- [x] 3.3 修改 `AppHeader.vue`：Mobile 下搜索框缩小为图标模式，添加汉堡菜单按钮
- [x] 3.4 修改 `NoteListView.vue`（笔记卡片列表）：Mobile 单列、Tablet 双列、Desktop 三列响应式布局
- [x] 3.5 Mobile 下 Content 区域 padding 调整为 16px，Tablet 调整为 20px

## 4. 基础设施 — 快捷键系统

- [x] 4.1 创建 `composables/useKeyboardShortcuts.ts`，提供声明式快捷键注册（key/modifier/handler/description/category），全局 keydown 监听（排除输入框内）
- [x] 4.2 在 `App.vue` 中注册核心快捷键：Ctrl+K（搜索）、Ctrl+N（新建笔记）、`?`（帮助面板）、Ctrl+[（返回）
- [x] 4.3 实现 `ShortcutPanel.vue` 组件：模态面板，按分类分组展示所有注册快捷键，ESC 关闭

## 5. UI 组件 — 骨架屏与空状态

- [x] 5.1 创建 `SkeletonCard.vue` 组件：模拟 NoteCard 的骨架占位（标题行 + 摘要行 + 标签区），shimmer pulse 动画，支持 `:count` prop
- [x] 5.2 创建 `SkeletonLine.vue` 组件：通用文本行骨架，支持 `width` / `height` props
- [x] 5.3 创建 `EmptyState.vue` 组件：图标 + 标题 + 描述 + 可选操作按钮，props: `icon` / `title` / `description` / `actionLabel` / `actionPath`

## 6. 前端路由完善

- [x] 6.1 在 `AppLayout.vue` 中为 `<router-view>` 添加 `<Transition>` 包裹，实现 200ms fade + translateY 页面切换动画（`mode="out-in"`）
- [x] 6.2 完善 `NotFoundView.vue`：添加返回首页按钮、搜索框建议（帮助用户找到内容），视觉更友好
- [x] 6.3 完善 `ImportManagerView.vue`：导入记录列表（文件名、时间、状态标签、进度指示器），分页加载，loading/error/empty 三态

## 7. Settings 页面完善

- [x] 7.1 重构 `SettingsView.vue`：左侧分类导航 + 右侧内容区布局，三个 Tab（个人信息 / 偏好设置 / API Key）
- [x] 7.2 实现"个人信息"面板：用户名和邮箱编辑表单，修改密码表单（当前密码 + 新密码 + 确认），表单验证
- [x] 7.3 实现"偏好设置"面板：AI 模型选择下拉、语言选择、每日发现开关、默认排序选择，保存到 `user_preferences`
- [x] 7.4 实现"API Key"面板：Key 列表（名称、前缀、时间、状态），创建新 Key 弹窗（展示完整明文 + 复制按钮），吊销确认对话框

## 8. 全页面加载/错误/空状态覆盖

- [x] 8.1 笔记列表页（NoteListView）：loading（SkeletonCard 6 个）、error（错误信息 + 重试）、empty（EmptyState "还没有笔记" + 创建按钮）
- [x] 8.2 笔记编辑器（NoteEditorView）：loading（SkeletonLine 标题行 + 多行正文骨架）、error（错误信息 + 返回按钮）
- [x] 8.3 标签管理页（TagManagerView）：loading、error、empty
- [x] 8.4 分类管理页（CategoryManagerView）：loading、error、empty
- [x] 8.5 发现页（DiscoveryWallView）：loading、error、empty
- [x] 8.6 图谱页（GraphView）：loading、error、empty
- [x] 8.7 对话页（ChatView）：loading、error、empty
- [x] 8.8 每日笔记页（DailyNoteView）：loading、error、empty
- [x] 8.9 搜索结果页（SearchResultView）：loading（搜索结果骨架）、error、empty（"未找到相关笔记"）

## 9. UI 一致性审查

- [x] 9.1 审查所有按钮：统一尺寸（h-36px）、圆角（`var(--radius-sm)`）、hover 效果、字重
- [x] 9.2 审查所有卡片：统一阴影（默认 `--shadow-sm`，hover `--shadow-md`）、边框、内边距
- [x] 9.3 审查所有颜色引用：确保使用 CSS 变量而非硬编码色值
- [x] 9.4 审查字重和间距体系：标题 600/正文 400，间距基于 4px 基准
- [x] 9.5 暗色模式逐页审查 checklist：确保所有页面在暗色模式下可读

## 10. CLI — serve 与 export 命令

- [x] 10.1 创建 `backend/app/cli/commands/serve.py`：实现 `ureka serve` 命令（--host/--port/--reload），uvicorn 启动 + rich 日志输出
- [x] 10.2 创建 `backend/app/cli/commands/export.py`：实现 `ureka export` 命令（--format markdown|json / --output / --tag / --category），Markdown tar.gz 打包和 JSON 导出
- [x] 10.3 在 `main.py` 中注册 serve 和 export 命令

## 11. CLI — tags 与 stats 命令

- [x] 11.1 创建 `backend/app/cli/commands/tags.py`：实现 `ureka tags list`（rich 表格列出所有标签）和 `ureka tags add`（创建标签，支持 --color / --description）
- [x] 11.2 创建 `backend/app/cli/commands/stats.py`：实现 `ureka stats` 命令（笔记数/字数/标签云等统计，rich Panel + Table 美化）
- [x] 11.3 在 `main.py` 中注册 tags 和 stats 命令

## 12. CLI — TUI 主菜单与输出美化

- [x] 12.1 实现 `ureka`（无参数）TUI 交互式主菜单：rich Live/Layout 渲染，键盘导航（↑↓/Enter/q），菜单项覆盖所有命令
- [x] 12.2 终端不支持 rich Live 时降级为纯文本菜单模式
- [x] 12.3 统一所有 CLI 命令输出风格：成功用绿色 Panel + ✓，错误用红色 Panel + ✗，表格用 rich Table，进度用 rich Progress
- [x] 12.4 重构现有 CLI 命令（notes/search/daily/setup）的输出以符合统一美化风格
