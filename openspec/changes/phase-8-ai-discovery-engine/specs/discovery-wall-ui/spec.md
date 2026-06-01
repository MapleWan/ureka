## ADDED Requirements

### Requirement: DiscoveryWall 页面布局
系统 SHALL 提供 DiscoveryWall 页面（路由 `/discovery`），包含三个功能区域：页面顶部标题区（标题 + 副标题）、今日重发现区域、灵感瀑布流区域、随机邂逅区域。页面 SHALL 使用卡片式布局，遵循项目 UnoCSS shortcuts 设计令牌。

#### Scenario: DiscoveryWall 页面渲染三区域
- **WHEN** 用户导航到 /discovery
- **THEN** 页面从上到下依次展示：页面标题 → 今日重发现卡片 → 灵感瀑布流 → 随机邂逅卡片

#### Scenario: 空状态展示
- **WHEN** 用户知识库中笔记少于 3 篇
- **THEN** 各区域显示引导性空状态文案（如"多写几篇笔记后，我会在这里帮你发现惊喜"）

#### Scenario: 加载状态展示
- **WHEN** DiscoveryWall 数据正在加载
- **THEN** 各区域显示骨架屏加载态

### Requirement: 今日重发现卡片
今日重发现区域 SHALL 展示 3-5 张推荐卡片。每张卡片 SHALL 包含：左侧 amber 强调条、笔记标题（可点击跳转）、遗忘天数（如"已遗忘 30 天"）、摘要（2 行截断）、标签 pills、时间戳。卡片布局 SHALL 为水平列表，响应式适配。

#### Scenario: 重发现卡片点击跳转
- **WHEN** 用户点击重发现卡片上的笔记标题
- **THEN** 跳转到该笔记的编辑/详情页

#### Scenario: 重发现卡片显示遗忘天数
- **WHEN** 某篇笔记上次编辑时间为 30 天前
- **THEN** 卡片上显示"已遗忘 30 天"的 amber 色标签

### Requirement: 灵感瀑布流
灵感瀑布流区域 SHALL 使用 Masonry（瀑布流）布局展示 AI 推荐的关联笔记卡片。卡片 SHALL 为不等高布局，响应式 1-3 列（移动端 1 列、平板 2 列、桌面 3 列）。每张卡片 SHALL 包含：AI 摘要（由 LLM 生成的笔记内容概要）、来源笔记标题引用、语义关联度指示器（amber 色圆点，越大越相关）。

#### Scenario: 瀑布流响应式列数
- **WHEN** 视口宽度 >= 1024px
- **THEN** 瀑布流为 3 列布局
- **WHEN** 视口宽度为 640-1023px
- **THEN** 瀑布流为 2 列布局
- **WHEN** 视口宽度 < 640px
- **THEN** 瀑布流为 1 列布局

#### Scenario: 瀑布流卡片点击
- **WHEN** 用户点击瀑布流中的笔记卡片
- **THEN** 跳转到该笔记详情，并在右侧面板展示灵感共振推荐

### Requirement: 随机邂逅卡片
随机邂逅区域 SHALL 展示一篇加权随机选中的笔记。卡片 SHALL 使用独特的 amber 边框样式、大号引用文字（笔记中的精彩摘录或内容片段）、笔记标题链接、标签 pills。"再来一页"按钮 SHALL 在点击后触发重新随机。

#### Scenario: 随机邂逅卡片样式
- **WHEN** 随机邂逅卡片渲染
- **THEN** 卡片有 2px amber 色边框、内边距较大、引用文字使用 serif 字体和较大字号

#### Scenario: 再来一页按钮
- **WHEN** 用户点击"再来一页"按钮
- **THEN** 卡片内容切换为另一篇随机笔记，带简短过渡动画

#### Scenario: 随机邂逅笔记点击跳转
- **WHEN** 用户点击随机邂逅的笔记标题
- **THEN** 跳转到该笔记详情页

### Requirement: Discovery Store
系统 SHALL 创建 Pinia store `discovery.ts`，管理发现页数据状态。Store SHALL 包含 `rediscoverItems`、`resonateItems`、`randomEncounter` 状态和对应的加载方法。

#### Scenario: Store 缓存发现数据
- **WHEN** 用户浏览 DiscoveryWall 后导航到其他页面再返回
- **THEN** 发现数据从 store 缓存读取，不重复请求（除非已过期 > 5 分钟）
