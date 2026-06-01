## MODIFIED Requirements

### Requirement: 响应式断点定义
系统 SHALL 定义三个响应式断点：Mobile（视口宽度 < 640px，对应 UnoCSS `sm:` 断点以下）、Tablet（640px ≤ 视口宽度 < 1024px）、Desktop（视口宽度 ≥ 1024px，对应 UnoCSS `lg:` 断点及以上）。`useResponsive` composable 继续提供 `isMobile`、`isTablet`、`isDesktop` 响应式 ref，但职责缩小为仅服务 JS 行为逻辑（如 Sidebar overlay 状态管理、路由切换时的条件操作）；显示/隐藏类响应式逻辑 SHALL 使用 UnoCSS 响应式变体（`sm:`、`md:`、`lg:` 等）实现。

#### Scenario: 窗口大小变化时断点实时更新
- **WHEN** 用户将浏览器窗口从 1200px 拖窄至 500px
- **THEN** `isDesktop` 变为 false，`isTablet` 短暂为 true 后变为 false，`isMobile` 最终为 true
- **AND** 所有依赖这些 ref 的 JS 行为逻辑即时响应
- **AND** 所有显示/隐藏类变化通过 CSS media query 自动生效，不触发 Vue 重渲染

#### Scenario: 移动端加载时正确识别
- **WHEN** 用户在 375px 宽的手机浏览器中打开应用
- **THEN** `isMobile` 为 true，`isTablet` 和 `isDesktop` 为 false

### Requirement: Mobile 布局适配（CSS-driven）
系统 SHALL 在 Mobile 断点（< 640px）下：
- Sidebar 默认隐藏，通过 Header 中的汉堡菜单按钮唤起为 overlay 模式
- Content 区域 padding 减小为 16px
- 笔记卡片列表为单列布局
- Header 搜索框仅显示搜索图标（隐藏输入框和快捷键提示）

上述显示/隐藏行为 SHALL 通过 UnoCSS 响应式变体（`sm:hidden`、`sm:block` 等）实现，而非 JS `v-if` 条件渲染。Sidebar overlay 的打开/关闭状态管理仍由 JS 控制。

#### Scenario: Mobile Sidebar overlay 唤起
- **WHEN** 用户在 Mobile 视口下点击 Header 中的汉堡菜单按钮
- **THEN** Sidebar 从左侧以 overlay 模式滑入（z-index 高于 content）
- **AND** 背景出现半透明遮罩层
- **AND** 点击遮罩层或导航项后 Sidebar 自动关闭

#### Scenario: Mobile 单列卡片布局
- **WHEN** 用户在 Mobile 视口下浏览笔记列表
- **THEN** 笔记卡片以单列排列，占满 content 宽度

### Requirement: Tablet 布局适配（CSS-driven）
系统 SHALL 在 Tablet 断点（640px - 1024px）下：
- Sidebar 正常显示（非 overlay）
- 笔记卡片列表为双列布局
- Content 区域 padding 为 20px

上述显示/隐藏行为 SHALL 通过 UnoCSS 响应式变体实现。

#### Scenario: Tablet 双列卡片布局
- **WHEN** 用户在 Tablet 视口下浏览笔记列表
- **THEN** 笔记卡片以双列网格排列
