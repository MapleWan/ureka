# Frontend Foundation Specification

## ADDED Requirements

### Requirement: Vue 3 + TypeScript + UnoCSS 项目创建
系统 SHALL 使用 Vite 创建 Vue 3 + TypeScript 前端项目，安装 Vue Router 4、Pinia、UnoCSS 作为核心依赖，并配置 `vite.config.ts` 使开发服务器代理 API 请求到 Backend 且集成 UnoCSS 插件。

#### Scenario: 开发服务器启动
- **WHEN** 执行 `npm run dev`
- **THEN** Vite 开发服务器启动成功
- **AND** 浏览器访问 `http://localhost:5173` 可见应用

#### Scenario: API 代理配置生效
- **WHEN** 前端请求 `/api/` 路径
- **THEN** Vite 代理转发请求到 Backend 服务（`http://backend:8000` 或 `http://localhost:8000`）

### Requirement: Vue Router 路由配置
系统 SHALL 配置 Vue Router 4，包含所有页面路由占位组件：`/notes`、`/notes/:id`、`/discovery`、`/graph`、`/chat`、`/chat/:sessionId`、`/daily`、`/daily/:date`、`/tags`、`/categories`、`/imports`、`/settings`、`/auth/login`、`/auth/register`，每个路由渲染对应的占位视图组件。

#### Scenario: 路由跳转正确渲染
- **WHEN** 用户导航到 `/notes`
- **THEN** 渲染 NoteListView 占位组件
- **AND** URL 栏显示 `/notes`

#### Scenario: 404 处理
- **WHEN** 用户导航到不存在的路由
- **THEN** 显示友好的 404 页面或重定向到首页

### Requirement: AppLayout 三栏布局组件
系统 SHALL 实现 `AppLayout.vue` 组件，包含 Header（高 56px，含标题区 + 全局搜索 + 新建按钮 + 用户头像占位）、Sidebar（宽 260px，含品牌标识 + 导航菜单 + 搜索框 + 快捷操作）和 Content（弹性宽度，max-width 1200px，padding 24px）三栏布局。

#### Scenario: 桌面端三栏布局
- **WHEN** 视口宽度 > 1024px
- **THEN** Header 固定在顶部，高 56px
- **AND** Sidebar 固定在左侧，宽 260px
- **AND** Content 占据剩余空间

#### Scenario: 移动端响应式
- **WHEN** 视口宽度 < 768px
- **THEN** Sidebar 默认隐藏，通过汉堡菜单按钮唤起 overlay 模式
- **AND** Content 区域 padding 减小为 16px
- **AND** Header 中显示 Sidebar 切换按钮

### Requirement: UnoCSS 原子化 CSS 引擎配置
系统 SHALL 配置 UnoCSS 作为原子化 CSS 引擎，其 `theme` 配置映射到 CSS 变量 Token（如 `colors.accent: 'var(--accent)'`），定义 `shortcuts` 封装设计系统组合模式（如 `btn-primary`、`card-surface`），并通过自定义 `rules` 支持设计系统特有技法（如 shadow-as-border）。

#### Scenario: UnoCSS 原子类基于 CSS 变量生效
- **WHEN** 组件中使用 `class="text-primary bg-surface"`
- **THEN** `text-primary` 解析为 `color: var(--text-primary)`，`bg-surface` 解析为 `background: var(--bg-surface)`
- **AND** 主题切换时颜色即时跟随 CSS 变量变化

#### Scenario: UnoCSS shortcuts 可用
- **WHEN** 组件中使用 `class="btn-primary"`
- **THEN** 自动展开为 `bg-accent text-white rounded-6px px-4 py-2` 等原子类组合
- **AND** Light/Dark 主题下颜色自动适配

#### Scenario: UnoCSS 按需生成
- **WHEN** 构建生产包时
- **THEN** 仅生成实际使用的原子类，不包含未使用的规则

### Requirement: 设计 Token CSS 变量系统
系统 SHALL 将 `prototype/css/variables.css` 的完整 CSS 变量体系迁移为 `frontend/src/styles/tokens.css`，包含共享 Token（字体、字号、行高、圆角、过渡、布局尺寸）、Light 主题 Token（`[data-theme="light"]`）和 Dark 主题 Token（`[data-theme="dark"]`），以及全局 Reset 样式和滚动条样式。CSS 变量是设计 Token 的唯一来源，UnoCSS 配置通过 `var(--token)` 引用这些变量。

#### Scenario: Light 主题 Token 可用
- **WHEN** `document.documentElement` 的 `data-theme` 属性为 `"light"`
- **THEN** 所有 CSS 变量使用 Vercel Light 色值（`--bg-root: #ffffff`、`--accent: #0a72ef`、`--text-primary: #171717` 等）

#### Scenario: Dark 主题 Token 可用
- **WHEN** `document.documentElement` 的 `data-theme` 属性为 `"dark"`
- **THEN** 所有 CSS 变量使用 Linear Dark 色值（`--bg-root: #08090a`、`--accent: #5e6ad2`、`--text-primary: #f7f8f8` 等）

#### Scenario: 主题切换即时生效
- **WHEN** JavaScript 修改 `data-theme` 属性
- **THEN** 所有使用 CSS 变量的元素即时更新颜色，无闪烁

### Requirement: 基础 UI 组件库
系统 SHALL 实现符合 `DESIGN.md` 规格的基础 UI 组件：Button（Primary/Secondary/Ghost 三种变体）、Input（含 placeholder、focus ring、disabled 状态）、Card（含 shadow-as-border / luminance-stacking 双主题差异）、Tag（普通标签 amber 色系 + AI 标签紫色变体样式占位）、Modal（含半透明遮罩 + 12px 圆角）、Toast（右上角弹出 + 3 秒自动消失 + info/success/warning/error 类型）、Dropdown（含分隔线和 hover 高亮）。

#### Scenario: Button Primary 样式
- **WHEN** 渲染 `<Button variant="primary">`
- **THEN** Light 主题下：`background: #0a72ef`，`color: #ffffff`，`border-radius: 6px`
- **AND** Dark 主题下：`background: #5e6ad2`，`color: #ffffff`，`border-radius: 6px`

#### Scenario: Card 双主题渲染
- **WHEN** Light 主题下渲染 `<Card>`
- **THEN** 使用 `box-shadow: rgba(0,0,0,0.08) 0px 0px 0px 1px, rgba(0,0,0,0.04) 0px 2px 2px, #fafafa 0px 0px 0px 1px`
- **WHEN** Dark 主题下渲染 `<Card>`
- **THEN** `background: #191a1b`，`border: 1px solid rgba(255,255,255,0.08)`

#### Scenario: Toast 自动消失
- **WHEN** 调用 `toast.success("操作成功")`
- **THEN** 右上角显示绿色成功提示
- **AND** 3 秒后自动消失

### Requirement: TypeScript 核心类型定义
系统 SHALL 定义核心实体 TypeScript 类型：`Note`（含 id、title、content、excerpt、word_count、is_pinned、is_archived、category_id、tags、created_at、updated_at）、`Tag`（含 id、name、color、description）、`Category`（含 id、name、parent_id、sort_order、children）、`User`（含 id、username、email、is_active）等，以及 API 通用响应类型 `ApiResponse<T>`。

#### Scenario: 类型定义可在组件中引用
- **WHEN** 开发者在 `.ts` 或 `.vue` 文件中 `import { Note, Tag } from '@/types'`
- **THEN** 获得完整的 TypeScript 类型提示和编译检查

### Requirement: API 客户端封装
系统 SHALL 基于 `fetch` API 封装 HTTP 客户端 `frontend/src/utils/api.ts`，支持自动附加 `Authorization: Bearer <token>` 请求头、401 响应时自动尝试刷新 Token（预留，待 Phase 2 完整实现）、统一的 JSON 解析和错误处理。

#### Scenario: API 请求自动附加 Token
- **WHEN** 用户已登录且发起 API 请求
- **THEN** 请求头包含 `Authorization: Bearer <access_token>`
- **AND** 请求头包含 `Content-Type: application/json`

#### Scenario: 统一错误处理
- **WHEN** API 返回非 2xx 状态码
- **THEN** 客户端解析统一错误格式并抛出有意义的错误信息
- **AND** 错误可通过 try/catch 或 `.catch()` 捕获
