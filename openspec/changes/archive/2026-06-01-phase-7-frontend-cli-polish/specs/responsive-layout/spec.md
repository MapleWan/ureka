## ADDED Requirements

### Requirement: 响应式断点定义
系统 SHALL 定义三个响应式断点：Mobile（视口宽度 < 640px）、Tablet（640px ≤ 视口宽度 < 1024px）、Desktop（视口宽度 ≥ 1024px），并通过 `useResponsive` composable 提供 `isMobile`、`isTablet`、`isDesktop` 响应式 ref。

#### Scenario: 窗口大小变化时断点实时更新
- **WHEN** 用户将浏览器窗口从 1200px 拖窄至 500px
- **THEN** `isDesktop` 变为 false，`isTablet` 短暂为 true 后变为 false，`isMobile` 最终为 true
- **AND** 所有依赖这些 ref 的 UI 元素即时响应

#### Scenario: 移动端加载时正确识别
- **WHEN** 用户在 375px 宽的手机浏览器中打开应用
- **THEN** `isMobile` 为 true，`isTablet` 和 `isDesktop` 为 false

### Requirement: Mobile 布局适配
系统 SHALL 在 Mobile 断点（< 640px）下：
- Sidebar 默认隐藏，通过 Header 中的汉堡菜单按钮唤起为 overlay 模式
- Content 区域 padding 减小为 16px
- 笔记卡片列表为单列布局
- Header 搜索框宽度缩小，仅显示搜索图标

#### Scenario: Mobile Sidebar overlay 唤起
- **WHEN** 用户在 Mobile 视口下点击 Header 中的汉堡菜单按钮
- **THEN** Sidebar 从左侧以 overlay 模式滑入（z-index 高于 content）
- **AND** 背景出现半透明遮罩层
- **AND** 点击遮罩层或导航项后 Sidebar 自动关闭

#### Scenario: Mobile 单列卡片布局
- **WHEN** 用户在 Mobile 视口下浏览笔记列表
- **THEN** 笔记卡片以单列排列，占满 content 宽度

### Requirement: Tablet 布局适配
系统 SHALL 在 Tablet 断点（640px - 1024px）下：
- Sidebar 正常显示（非 overlay）
- 笔记卡片列表为双列布局
- Content 区域 padding 为 20px

#### Scenario: Tablet 双列卡片布局
- **WHEN** 用户在 Tablet 视口下浏览笔记列表
- **THEN** 笔记卡片以双列网格排列
