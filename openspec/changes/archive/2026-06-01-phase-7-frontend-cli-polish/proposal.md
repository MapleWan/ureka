## Why

Phase 1-6 已交付 MVP 核心功能（注册登录、笔记 CRUD、标签分类、全文搜索、附件上传、每日笔记），但前端 UI 仍存在占位页面和交互粗糙问题，CLI 仅有基础命令（setup、notes、search、daily），缺乏完整性。Phase 7 的目标是在 MVP 基础上打磨 UI 细节、补全设置页、实现暗色模式/响应式适配、收尾 CLI 命令，使产品达到可日常使用的完善度，为 Phase 8（AI 增强）提供稳定的 UI 基础设施。

## What Changes

- **前端路由完善**：SettingsView 实现完整的个人信息编辑、偏好设置、API Key 管理面板；ImportManager 页面完善导入记录列表与状态展示；路由过渡动画
- **暗色模式**：实现 Light/Dark 双主题切换按钮，localStorage 持久化，支持跟随系统主题（auto 模式）
- **响应式适配**：Mobile (<640px) sidebar overlay 模式 + 单列卡片布局；Tablet (640-1024px) 双列适配
- **骨架屏与空状态**：Skeleton 组件覆盖列表卡片和编辑区加载态；EmptyState 组件覆盖列表空、搜索无结果等场景
- **Toast 通知系统**：全局 Toast 系统统一操作反馈，支持 info/success/warning/error 四种类型
- **快捷键系统**：`?` 触发热键帮助面板，列出所有可用快捷键（Ctrl+K 搜索、Ctrl+N 新建笔记、Ctrl+S 保存等）
- **UI 一致性审查**：统一按钮/卡片/间距/字重/阴影，确保所有组件遵循 DESIGN.md 的设计 Token
- **加载/错误状态覆盖**：所有页面覆盖 loading、error、empty 三种边界状态
- **CLI 收尾**：新增 `ureka serve`、`ureka tags`、`ureka stats`、`ureka export` 命令，实现 TUI 交互式主菜单，统一 CLI 输出美化
- **Settings 页面完善**：个人信息编辑（修改密码）、偏好设置（AI 模型选择、语言、主题、每日发现开关）、API Key 管理面板

## Capabilities

### New Capabilities

- `dark-mode-theme`: 暗色模式切换与持久化，支持 Light / Dark / Auto（跟随系统）三种模式
- `responsive-layout`: 响应式布局适配，Mobile (<640px) 和 Tablet (640-1024px) 断点适配
- `skeleton-empty-states`: 骨架屏加载组件与空状态占位组件
- `toast-notification-system`: 全局 Toast 通知系统，统一操作反馈
- `keyboard-shortcuts`: 快捷键系统与 `?` 帮助面板
- `ui-polish-loading-states`: 全页面 loading / error / empty 三态覆盖与 UI 一致性审查
- `route-transitions`: 路由切换过渡动画
- `settings-page`: 设置页完善（个人信息编辑、偏好设置、API Key 管理面板）
- `import-manager-page`: 导入管理页面完善（导入记录列表、状态显示）
- `cli-serve-export`: CLI `ureka serve` 和 `ureka export` 命令
- `cli-tags-stats`: CLI `ureka tags` 和 `ureka stats` 命令
- `cli-tui`: CLI TUI 交互式主菜单与输出美化

### Modified Capabilities

<!-- Phase 7 是对已有功能的完善和新增，不修改现有 spec 级别的需求行为 -->

## Impact

- **前端**：新增/完善 Skeleton、EmptyState、Toast、ShortcutPanel 组件；重构 SettingsView、ImportManagerView；修改 AppLayout（暗色模式切换按钮）；修改 router（过渡动画）；修改所有页面（添加 loading/error/empty 状态覆盖）
- **后端 CLI**：`backend/app/cli/` 新增 serve、tags、stats、export 命令文件；修改 `main.py`（注册新命令 + TUI 入口）
- **CSS 变量**：验证并补充暗色模式下的所有 Token 变量值
- **依赖**：CLI 新增依赖 `uvicorn`（serve 命令已包含在 FastAPI 生态中）、`rich`（TUI 和输出美化）
