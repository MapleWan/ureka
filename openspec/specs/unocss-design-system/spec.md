## ADDED Requirements

### Requirement: UnoCSS Shortcuts 设计系统
系统 SHALL 在 `uno.config.ts` 中定义分层 shortcuts，统一组件样式来源。

#### Scenario: 按钮样式统一
- **WHEN** 开发者在任何组件中使用 `<button class="btn-primary">`
- **THEN** 按钮自动应用主色背景、白色文字、统一圆角、内边距和 hover 效果
- **AND** 所有主按钮在视觉上保持一致，无需在各组件中重复定义样式

#### Scenario: 筛选按钮组统一
- **WHEN** 开发者在列表页中使用 `filter-group` + `filter-btn` + `filter-btn-active` shortcuts
- **THEN** 筛选按钮组渲染为统一的 segmented control 样式（圆角容器 + 激活态阴影）
- **AND** 与 NoteListView 中现有筛选按钮组视觉效果一致

#### Scenario: 基础输入框统一
- **WHEN** 开发者在表单中使用 `<input class="input-base">`
- **THEN** 输入框自动应用统一背景、边框、圆角、内边距和 focus 环样式
- **AND** 与 SidebarNav 搜索框和 Header 搜索框的基础样式一致

### Requirement: 组件 Scoped CSS 精简
系统 SHALL 将组件 `<style scoped>` 中的样式迁移至 UnoCSS 原子类 + shortcuts，仅保留以下三类样式在 scoped CSS 中：
1. Vue `<Transition>` 配套的动画/过渡样式
2. `:deep()` 深度选择器样式
3. 不适合用原子类表达的复杂布局（>10 行 CSS 的嵌套 flex/grid）

#### Scenario: 组件模板中使用 UnoCSS 原子类
- **WHEN** 开发者查看改造后的 SidebarNav.vue 模板
- **THEN** template 中的元素通过 `class` 属性使用 UnoCSS 原子类和 shortcuts 表达样式
- **AND** `<style scoped>` 块行数相比改造前减少 60% 以上

#### Scenario: 视觉一致性
- **WHEN** 改造完成并构建部署
- **THEN** 所有组件的视觉效果（颜色、间距、字重、圆角、阴影）与改造前完全一致
- **AND** 响应式行为（断点切换、侧边栏 overlay）与改造前完全一致
