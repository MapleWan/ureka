## ADDED Requirements

### Requirement: SkeletonCard 骨架屏组件
系统 SHALL 提供 `SkeletonCard.vue` 组件，模拟笔记卡片的布局占位，包含：标题占位行（宽度 60-80%）、摘要占位行（2-3 行，宽度变化）、标签占位区（2-3 个圆角矩形）。所有占位元素使用 CSS pulse/shimmer 动画指示加载中状态。支持 `:count` prop 控制渲染数量。

#### Scenario: 笔记列表加载中显示骨架卡片
- **WHEN** 笔记列表数据正在加载
- **THEN** 页面显示 6 个 SkeletonCard（默认 count），排列方式与笔记卡片一致
- **AND** 每个骨架卡片有脉冲动画

#### Scenario: 编辑区加载中显示骨架
- **WHEN** 笔记编辑器正在加载笔记内容
- **THEN** 编辑区显示标题行骨架 + 多行文本骨架
- **AND** 右侧面板显示占位骨架

### Requirement: SkeletonLine 通用骨架组件
系统 SHALL 提供 `SkeletonLine.vue` 组件，渲染单行文本骨架占位，支持 `width` prop（如 `"60%"`、`"120px"`）和 `height` prop 控制尺寸。

#### Scenario: 文本骨架行渲染
- **WHEN** 使用 `<SkeletonLine width="80%" />`
- **THEN** 渲染一个宽度为 80%、高度为默认 16px 的圆角矩形，带 pulse 动画

### Requirement: EmptyState 空状态组件
系统 SHALL 提供 `EmptyState.vue` 组件，在列表为空或搜索无结果时展示引导界面。支持 props：`icon`（emoji 或图标，默认 "📝"）、`title`（标题文字）、`description`（描述文字）、`actionLabel`（操作按钮文字）、`actionPath`（操作按钮跳转路由，可选）。

#### Scenario: 笔记列表为空
- **WHEN** 用户尚无任何笔记，进入笔记列表页
- **THEN** 显示 EmptyState，图标为 "📝"，标题为 "还没有笔记"，描述为 "创建你的第一篇笔记，开始构建知识库"
- **AND** 显示 "创建笔记" 按钮，点击跳转到编辑器

#### Scenario: 搜索无结果
- **WHEN** 用户搜索关键词但无匹配结果
- **THEN** 显示 EmptyState，图标为 "🔍"，标题为 "未找到相关笔记"，描述为 "尝试使用不同的关键词搜索"

#### Scenario: 无操作按钮的空状态
- **WHEN** EmptyState 不传入 `actionLabel` 和 `actionPath`
- **THEN** 不显示操作按钮，仅展示图标、标题和描述
