## Context

Phase 1-6 已完成 MVP 功能开发，前端具备基础布局（AppLayout 三栏结构）、核心页面（笔记列表/编辑器、发现页、图谱、对话、每日笔记、标签/分类管理）和基础组件库（BaseButton、BaseCard、BaseInput、BaseModal、BaseTag、BaseToast、BaseDropdown、Pagination、TagSelector、CategorySelector）。但存在以下待完善点：

- **SettingsView** 和 **ImportManagerView** 为占位组件，无实际功能
- **暗色模式** 主题切换按钮已存在于 AppHeader，但仅支持 light/dark 手动切换，不支持 Auto（跟随系统）模式，且部分组件暗色下颜色可能不完整
- **响应式** 仅有 Sidebar overlay 的设计意图，未完整实现 Mobile/Tablet 适配
- **加载态** 各页面缺少骨架屏和统一的 loading/error/empty 状态覆盖
- **Toast** 通过 `window.__ureka_toast` 全局访问，不够 Vue-idiomatic
- **快捷键** 仅在搜索框显示 Ctrl+K 提示，无统一的快捷键注册系统和帮助面板
- **CLI** 仅有 setup、notes、search、daily 四个命令，缺少 serve、tags、stats、export、TUI 主菜单
- **路由过渡** 无页面切换动画

技术栈：Vue 3 (Composition API + `<script setup>`) + TypeScript + Pinia + Vue Router 4 + UnoCSS。CLI 使用 Click + rich。

## Goals / Non-Goals

**Goals:**
- 完善暗色模式：支持 Light / Dark / Auto 三种模式，Auto 跟随 `prefers-color-scheme` 媒体查询
- 实现响应式布局：Mobile (<640px) sidebar overlay + 单列卡片，Tablet (640-1024px) 双列卡片
- 构建可复用的 Skeleton 和 EmptyState 通用组件
- 将 Toast 重构为 composable API（`useToast()`），替代 `window.__ureka_toast`
- 实现统一的快捷键注册系统与 `?` 帮助面板
- 为所有页面覆盖 loading / error / empty 三态
- 完善 SettingsView（个人信息编辑、偏好设置、API Key 管理）和 ImportManagerView（导入记录列表）
- 添加路由过渡动画
- CLI 新增 serve、tags、stats、export 命令，实现 TUI 交互式主菜单，统一 rich 输出美化
- UI 一致性审查：确保所有组件按钮/卡片/间距/字重/阴影遵循 DESIGN.md Token

**Non-Goals:**
- 不引入新的 UI 组件库（继续使用自建组件 + UnoCSS）
- 不改动后端 API 逻辑（Phase 7 专注前端和 CLI）
- 不实现新的后端 API 端点（Settings 页使用的用户偏好和 API Key API 已在 Phase 2 实现；ImportManager 使用的导入 API 需确认）
- 不实现 E2E 测试（属于 Phase 9）

## Decisions

### 1. 主题系统架构

**决策**：基于 `data-theme` 属性 + CSS 变量的方案，扩展为三种模式。

- `data-theme="light"` → 强制浅色
- `data-theme="dark"` → 强制深色
- `data-theme="auto"` → 通过 `matchMedia('(prefers-color-scheme: dark)')` 动态跟随系统

**实现**：创建 `composables/useTheme.ts`，封装主题读取、切换、持久化（localStorage key: `theme`，合法值: `light` | `dark` | `auto`）。在 App.vue 的 `onMounted` 中初始化。监听 `matchMedia` 的 change 事件以实时跟随系统切换。

**替代方案**：使用 CSS `prefers-color-scheme` 媒体查询直接实现，但无法支持用户手动覆盖（"我系统是 dark 但想在此应用中使用 light"）。当前方案兼顾灵活性与标准兼容。

### 2. 响应式布局策略

**决策**：CSS-first 响应式 + JS 辅助 Sidebar overlay 行为。

- 主要使用 UnoCSS 响应式变体（`lt-sm:`、`lt-md:` 等）或原生 CSS media queries
- 定义两个断点：Mobile `< 640px`（对应 UnoCSS `sm:`），Tablet `640px - 1024px`（对应 UnoCSS `md:` 断点）
- Sidebar overlay 模式：Mobile 下 Sidebar 默认隐藏，通过 Header 汉堡按钮唤起为 overlay（z-index 高于 content），点击遮罩层或导航后关闭
- 响应式状态通过 `composables/useResponsive.ts` 提供 `isMobile`、`isTablet`、`isDesktop` 响应式 ref

**理由**：CSS-first 减少 JS 开销；Sidebar overlay 需要 JS 控制显示/隐藏状态，这是合理的边界。

### 3. Toast 系统重构

**决策**：将 Toast 从 `window.__ureka_toast` 全局变量重构为 Pinia store + composable。

- 创建 `stores/toast.ts`：管理 toast 消息队列、自动移除定时器
- 创建 `composables/useToast.ts`：暴露 `toast.info(msg)`、`toast.success(msg)`、`toast.warning(msg)`、`toast.error(msg)` 方法
- BaseToast 组件从 store 读取消息列表并渲染

**理由**：Pinia store 是 Vue 生态的标准状态共享方式，支持 devtools 调试，避免全局变量污染。现有 BaseToast 的 UI 和动画已可用，仅需重构数据流。

### 4. 快捷键系统

**决策**：创建 `composables/useKeyboardShortcuts.ts`，提供声明式快捷键注册。

```typescript
// 注册模式
useKeyboardShortcuts([
  { key: 'k', ctrl: true, handler: () => searchStore.openOverlay(), description: '全局搜索' },
  { key: 'n', ctrl: true, handler: () => router.push('/notes?new=1'), description: '新建笔记' },
  { key: '?', handler: () => shortcutPanelOpen.value = true, description: '显示快捷键帮助' },
])
```

- 快捷键注册在 `App.vue` 层面统一管理，通过 `onMounted` 注册全局 `keydown` 监听
- 快捷键帮助面板（`ShortcutPanel.vue`）读取所有注册的快捷键并展示分类列表
- 编辑器内的快捷键（Ctrl+S 保存等）由编辑器组件自行处理，不冲突

**理由**：声明式注册集中管理，便于维护和展示帮助面板；编辑器快捷键在组件内隔离，避免跨层级冲突。

### 5. 骨架屏与空状态

**决策**：创建两个通用组件：

- `SkeletonCard.vue`：模拟 NoteCard 布局的占位块（含脉冲动画），支持 `:count` prop 控制数量
- `SkeletonLine.vue`：通用文本行骨架，用于编辑区加载态
- `EmptyState.vue`：图标 + 标题 + 描述 + CTA 按钮，props: `icon`、`title`、`description`、`actionLabel`、`actionPath`

骨架屏使用 CSS `@keyframes` 实现 shimmer/pulse 动画，颜色基于 `var(--bg-hover)` 和 `var(--bg-surface)` 确保双主题下可用。

**理由**：独立组件复用，避免在每个页面重复实现骨架逻辑。

### 6. CLI 架构扩展

**决策**：遵循现有 CLI 结构（`backend/app/cli/commands/*.py`），每个命令组一个文件。

新增文件：
- `commands/tags.py`：`ureka tags list`、`ureka tags add`
- `commands/stats.py`：`ureka stats`
- `commands/serve.py`：`ureka serve`
- `commands/export.py`：`ureka export`

TUI 主菜单：当用户执行 `ureka`（无参数）时，使用 `rich.live` + `rich.layout` 渲染交互式菜单，键盘导航（↑↓选择、Enter确认、q退出）。

统一美化：所有命令输出使用 `rich.console.Console` + `rich.table.Table` + `rich.panel.Panel`。

**理由**：与现有 CLI 结构一致，每个命令独立文件便于维护。

### 7. 路由过渡动画

**决策**：使用 Vue `<RouterView v-slot>` + `<Transition>` 实现 fade 过渡。

```vue
<router-view v-slot="{ Component }">
  <transition name="page-fade" mode="out-in">
    <component :is="Component" />
  </transition>
</router-view>
```

动画：200ms fade + 轻微 translateY(4px)，使用 CSS transition，opacity 和 transform。

**理由**：Vue 原生 Transition 组件零依赖，简单可靠，符合 Phase 7 "UI 打磨"定位。

## Risks / Trade-offs

- **[暗色模式覆盖不全]** → 风险：部分页面/组件在暗色模式下颜色异常。缓解：创建暗色模式 checklist，逐页面审查；Phase 7 末尾做 UI 一致性审查（任务 7.2.8）
- **[响应式 Sidebar overlay 交互在移动端体验不佳]** → 风险：overlay 动画卡顿或手势冲突。缓解：使用 CSS transform 而非 left/right 动画（GPU 加速）；遮罩层点击关闭简单可靠
- **[Toast store 重构引入 breaking change]** → 风险：现有代码中使用 `window.__ureka_toast` 的地方需要迁移。缓解：grep 全量搜索引用点，统一替换为 `useToast()` composable
- **[CLI TUI 复杂度]** → 风险：rich 的 Live/Layout API 在 Windows 终端兼容性。缓解：检测终端能力，不支持时降级为纯文本模式
- **[ImportManager 页面依赖后端 API]** → 风险：导入管理 API 可能尚未完整实现。缓解：如果后端 API 缺失，ImportManager 页面展示基于 mock 数据的 UI 骨架，标记为 "待后端 API 就绪"
