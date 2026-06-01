## ADDED Requirements

### Requirement: 全页面加载状态覆盖
系统 SHALL 为所有数据驱动的页面提供 loading 状态展示：笔记列表页、笔记编辑器页、标签管理页、分类管理页、发现页、图谱页、对话页、每日笔记页、搜索页、导入管理页、设置页。loading 状态下使用骨架屏组件（SkeletonCard/SkeletonLine）展示，而非空白或旋转 spinner。

#### Scenario: 笔记列表加载中
- **WHEN** 用户进入笔记列表页，数据正在请求中
- **THEN** 显示 SkeletonCard 骨架卡片网格（6 个），而非空白页面

#### Scenario: 数据加载完成
- **WHEN** API 返回数据后
- **THEN** 骨架消失，实际内容以 fade 过渡动画出现

### Requirement: 全页面错误状态覆盖
系统 SHALL 为所有数据驱动的页面提供 error 状态展示。错误状态下显示错误信息 + "重试"按钮，点击重试按钮重新发起数据请求。

#### Scenario: 笔记列表加载失败
- **WHEN** GET /api/v1/notes 请求失败（网络错误或服务端错误）
- **THEN** 显示错误提示卡片，包含错误原因简述和"重试"按钮
- **AND** 点击"重试"重新发起请求

#### Scenario: 重试成功
- **WHEN** 用户在错误状态下点击"重试"且请求成功
- **THEN** 错误提示消失，显示正常数据列表

### Requirement: 全页面空状态覆盖
系统 SHALL 为所有列表/集合页面提供 empty 状态展示。使用 EmptyState 组件展示引导性内容，包含图标、标题、描述和可选的操作按钮。

#### Scenario: 标签列表为空
- **WHEN** 用户尚未创建任何标签，进入标签管理页
- **THEN** 显示 EmptyState，图标 "🏷️"，标题 "还没有标签"

#### Scenario: 发现页无推荐内容
- **WHEN** 发现引擎未返回任何推荐笔记（如用户笔记量不足）
- **THEN** 显示 EmptyState，图标 "✨"，描述 "积累更多笔记后，发现引擎将为你推荐有趣的内容"

### Requirement: UI 一致性审查
系统 SHALL 对所有页面和组件进行 UI 一致性审查，确保：
- 所有按钮使用统一的尺寸（h-36px）和圆角（`var(--radius-sm)`）
- 所有卡片使用一致的阴影（`var(--shadow-sm)` 默认，hover 时 `var(--shadow-md)`）和边框
- 字重体系一致：标题 600、正文 400、辅助文字 400
- 间距体系一致：使用 4px 基准间距（4/8/12/16/20/24/32）
- 颜色 Token 使用一致：不出现硬编码颜色值（除 accent 文字白色外）

#### Scenario: 按钮一致性
- **WHEN** 审查应用中所有按钮元素
- **THEN** 主按钮、次要按钮、文字按钮、图标按钮的尺寸、颜色、圆角、hover 效果一致

#### Scenario: 无硬编码颜色
- **WHEN** 搜索所有 Vue 组件 `<style>` 块
- **THEN** 颜色值均为 CSS 变量引用（`var(--*)`），不出现 `#xxx` 或 `rgb()` 硬编码颜色（白色 `#fff` 和纯黑除外）
