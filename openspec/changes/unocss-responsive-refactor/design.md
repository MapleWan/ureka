## Context

当前前端样式架构为三层：

```
tokens.css (CSS 自定义属性 — 真理源)
    ↓ 映射
uno.config.ts (theme → CSS vars, shortcuts)
    ↓ 生成
virtual:uno.css (按需原子类)
```

但实际组件中，绝大部分样式写在 `<style scoped>` 中，UnoCSS 原子类和 shortcuts 使用率极低。响应式控制以 JS `v-if` 为主（`isMobile` / `isTablet`），仅有少量 CSS `@media` 查询（NoteListView grid、NoteEditorView padding）。

技术栈：Vue 3 (Composition API + `<script setup>`) + UnoCSS 0.65.4 + Vite 6。

## Goals / Non-Goals

**Goals:**
- 将响应式显示/隐藏逻辑从 JS `v-if` 迁移到 UnoCSS 响应式变体（`sm:`、`md:`、`lg:`）
- 将组件中重复的样式模式提取为 UnoCSS shortcuts
- 将组件 scoped CSS 精简 60-80%，常见样式通过原子类 + shortcuts 表达
- `useResponsive` 保留但职责缩小为仅提供 JS 行为逻辑所需的断点状态
- 视觉效果和行为与改造前完全一致

**Non-Goals:**
- 不修改设计令牌（tokens.css 中的 CSS 变量值不变）
- 不改变断点值（Mobile < 640px, Tablet 640-1024px, Desktop ≥ 1024px 不变）
- 不引入新的 UI 组件库
- 不引入 attributify 模式（作为可选后续优化，本次不强制）
- 不修改 UnoCSS 版本（保持 0.65.4）

## Decisions

### 1. 响应式策略：CSS-first，JS 辅助

**决策**：将显示/隐藏类响应式逻辑从 JS `v-if` 迁移到 UnoCSS 响应式变体。

```
改造前（JS-driven）:
  v-if="isMobile"          → 组件重建
  :class="{ 'compact': isMobile }" → JS 计算 class

改造后（CSS-driven）:
  class="sm:hidden"         → CSS media query，无重建
  class="sm:min-w-240px"   → CSS 断点变体
```

**JS 仍然负责的场景**（这些不能用 CSS 替代）：
- Sidebar overlay 的打开/关闭状态管理（`sidebarOpen` ref）
- 路由切换时自动关闭 mobile sidebar（`watch(route, ...)`）
- NoteEditorView 中移动端默认折叠侧面板（`showSidePanel` ref）

**理由**：CSS media query 不触发 Vue 重渲染，性能更好；代码更声明式。JS 保留仅用于有副作用的交互行为。

### 2. Shortcuts 分层策略

**决策**：按使用频率和抽象层级将 shortcuts 分为三层。

**Layer 1 — 基础组件（高频复用）**：
```typescript
// 按钮系
"btn-primary"    // 主按钮 — 已存在
"btn-secondary"  // 次按钮 — 已存在
"btn-ghost"      // 幽灵按钮 — 已存在
"btn-icon"       // 图标按钮（header-btn 模式）
"btn-new"        // 新建按钮（accent + icon + text）

// 输入系
"input-base"     // 基础输入框
"input-search"   // 搜索输入框

// 布局系
"app-shell"      // 应用壳 — 已存在

// 导航系
"nav-item"       // 导航项 — 已存在
"nav-item-active" // 激活导航项 — 已存在
```

**Layer 2 — 业务模式（中频）**：
```typescript
// 筛选器
"filter-group"   // 筛选按钮组容器
"filter-btn"     // 筛选按钮
"filter-btn-active" // 激活态筛选按钮

// 选择器
"select-base"    // 基础下拉选择

// 标签
"tag-pill"       // 标签胶囊 — 已存在
"tag-ai"         // AI 标签 — 已存在
```

**Layer 3 — 一次性样式保留在 scoped CSS 中**：
复杂布局（如 NoteEditorView 的编辑区/预览区并排）、动画（transitions）、深度选择器（`:deep()`）等不适合抽象为 shortcut 的样式，保留在 `<style scoped>` 中。

**理由**：分层避免 shortcuts 膨胀，保持 uno.config.ts 可维护。一次性使用的样式抽象为 shortcut 反而增加理解成本。

### 3. 组件 scoped CSS 精简原则

**决策**：组件 scoped CSS 仅保留以下三类样式：

1. **动画/过渡**：`@keyframes`、`transition`、Vue `<Transition>` 配套的 `.xxx-enter-active` 等
2. **深度选择器**：`:deep()` 用于修改子组件/Markdown 渲染内容样式
3. **复杂布局**：不适合用原子类表达的嵌套 flex/grid 布局（通常 >10 行 CSS）

其他所有样式（颜色、间距、字重、圆角、边框、阴影、基础 flex/grid）通过 UnoCSS 原子类 + shortcuts 表达。

**理由**：明确边界，避免"要不要迁移"的反复纠结。

### 4. 增量迁移顺序

**决策**：按影响面从大到小分 4 个 Phase 迁移。

```
Phase 1: 基础设施（uno.config.ts + useResponsive.ts）
    ↓
Phase 2: Layout 组件（AppLayout + AppHeader + SidebarNav）
    ↓
Phase 3: 基础通用组件（BaseButton, BaseCard, BaseInput, BaseModal, BaseTag, BaseDropdown, Pagination, SkeletonCard, SkeletonLine, EmptyState）
    ↓
Phase 4: 业务页面组件（NoteListView, NoteEditorView, NoteCard, 各管理页面等）
```

每个 Phase 独立可验收：Phase 1 完成后 UnoCSS 生成正确的原子类；Phase 2 完成后核心布局响应式切换为 CSS-driven；以此类推。

## Risks / Trade-offs

- **[模板可读性下降]** → 长原子类字符串可能降低模板可读性。缓解：高频模式封装为 shortcuts；复杂布局保留 scoped CSS；不强制纯原子类
- **[迁移不完整导致双模式并存]** → 风险：部分组件迁移、部分未迁移，维护时更混乱。缓解：分 Phase 迁移，每个 Phase 有明确的完成边界；优先完成 Phase 1-3（覆盖所有基础组件），Phase 4 的业务页面可逐步来
- **[Shortcuts 命名冲突]** → 风险：新增 shortcuts 可能与现有 UnoCSS 工具类或未来版本冲突。缓解：使用 `btn-`、`input-`、`filter-` 等命名空间前缀
- **[视觉回归]** → 风险：迁移过程中可能引入像素级差异。缓解：每个 Phase 完成后在浏览器中逐页对比；优先确保 layout 层面（间距、断点行为）无回归
