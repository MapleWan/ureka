## Why

Phase 7 引入了 UnoCSS + `useResponsive` composable + CSS 自定义属性的前端样式架构。设计文档明确提出了"CSS-first 响应式 + JS 辅助 Sidebar overlay 行为"的策略，但实际落地时出现了偏差：

- **响应式逻辑以 JS `v-if` 为主**：AppLayout、AppHeader、NoteEditorView 均通过 `isMobile` / `isTablet` ref 控制 DOM 的显示隐藏，导致窗口 resize 时触发 Vue 组件重建
- **UnoCSS 使用停留在表面**：uno.config.ts 定义了优秀的 shortcuts（btn-primary、card-surface、nav-item 等），但组件模板中几乎不使用，每个组件仍在 `<style scoped>` 中重复定义相同样式
- **三种样式模式并存**：JS v-if 响应式 + CSS @media 查询 + UnoCSS shortcuts 定义，互不统属，维护时需要在三种模式间切换

这次改造的目标是**让 UnoCSS 真正成为样式的主力层**，将响应式控制从 JS 迁移到 CSS，统一组件样式来源，兑现 Phase 7 的设计意图。

## What Changes

- **uno.config.ts 增强**：扩充 shortcuts 覆盖现有组件的高频样式模式，考虑引入 attributify 模式（可选）
- **响应式策略重构**：将 `v-if="isMobile"` 式的 JS 条件渲染替换为 UnoCSS 响应式变体（`sm:`、`lg:` 等），`useResponsive` 保留但职责缩小为仅服务 JS 行为逻辑
- **组件样式迁移**：将各组件的 scoped CSS 逐步迁移为 UnoCSS 原子类 + shortcuts，削减 60-80% 的 scoped CSS 代码量
- **设计令牌层级不变**：tokens.css（CSS 自定义属性）继续作为真理源，UnoCSS theme 映射到它

## Capabilities

### Modified Capabilities

- `responsive-layout`: 响应式实现从 JS-driven 迁移为 CSS-driven，断点保持一致（Mobile < 640px, Tablet 640-1024px, Desktop ≥ 1024px），行为不变

### New Capabilities

- `unocss-design-system`: UnoCSS 作为设计系统的工程化落地层，通过 shortcuts + theme + variants 统一组件样式来源

## Impact

- **前端**：修改 uno.config.ts（增强 shortcuts），修改 20+ 个 Vue 组件（模板 class 迁移 + scoped CSS 精简），修改 useResponsive.ts（职责缩小）
- **无后端变更**
- **无新增依赖**（UnoCSS 已在 devDependencies 中）
- **风险**：改造不完整会导致两种模式并存更混乱 → 通过分阶段增量迁移 + 每个 Phase 独立验收来缓解
