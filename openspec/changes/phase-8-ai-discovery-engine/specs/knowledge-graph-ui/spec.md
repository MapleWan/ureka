## ADDED Requirements

### Requirement: GraphView 页面
系统 SHALL 提供 GraphView 页面（路由 `/graph`），使用 D3.js 力导向图展示用户知识库的笔记关联网络。节点 SHALL 表示笔记，连线 SHALL 表示笔记间的关联关系。页面 SHALL 包含图谱画布（主体区域）、工具栏和图例。

#### Scenario: 图谱页面渲染
- **WHEN** 用户导航到 /graph
- **THEN** 页面渲染力导向图，节点为圆形，连线为直线/曲线，节点标签为笔记标题（截断至 15 字符）

#### Scenario: 空知识库状态
- **WHEN** 用户笔记少于 2 篇（无法形成关联）
- **THEN** 显示引导性空状态"创建更多笔记并添加链接后，知识图谱会在这里展现"

#### Scenario: 加载状态
- **WHEN** 图谱数据正在加载
- **THEN** 画布区域显示骨架屏或加载指示器

### Requirement: 图谱节点与连线
图谱节点 SHALL 使用圆形表示笔记。节点大小 SHALL 反映关联度（关联越多节点越大）。连线 SHALL 分为两种：实线表示笔记间的显式链接（Markdown 中的 `[[链接]]` 语法），虚线（accent/amber 色）表示 AI 推荐的语义关联。活跃笔记节点 SHALL 使用主题主色，归档笔记节点 SHALL 使用灰色。

#### Scenario: 显式链接为实线
- **WHEN** 笔记 A 中包含指向笔记 B 的 `[[链接]]`
- **THEN** A 和 B 之间绘制实线

#### Scenario: AI 推荐关联为虚线
- **WHEN** 笔记 C 和笔记 D 语义相似度超过阈值（cosine > 0.5）
- **THEN** C 和 D 之间绘制 amber 色虚线

#### Scenario: 归档笔记灰色显示
- **WHEN** 某篇笔记被归档
- **THEN** 其节点显示为灰色，与其他节点视觉区分

### Requirement: 图谱交互
图谱 SHALL 支持以下交互：缩放（鼠标滚轮）、平移（拖拽空白区域）、节点拖拽（拖拽节点调整位置）、悬停放大（悬停节点时放大至 120% 并显示 tooltip 含笔记标题和摘要）、点击跳转（点击节点跳转到笔记详情页）。

#### Scenario: 滚轮缩放
- **WHEN** 用户在图谱画布上使用鼠标滚轮
- **THEN** 图谱以鼠标位置为中心缩放，范围 0.1x-3x

#### Scenario: 节点悬停 tooltip
- **WHEN** 用户鼠标悬停在某个节点上
- **THEN** 显示 tooltip：笔记标题、摘要（1 行截断）、标签数、关联数

#### Scenario: 节点点击跳转
- **WHEN** 用户点击某个节点
- **THEN** 路由导航到该笔记的详情/编辑页

#### Scenario: 节点拖拽
- **WHEN** 用户拖拽某个节点到新位置
- **THEN** 节点固定在新位置（力导向模拟对该节点失效），双击释放节点回归力导向布局

### Requirement: 图谱工具栏
图谱工具栏 SHALL 包含以下控件：缩放按钮（+/-）、聚焦/重置按钮（恢复默认视图和力导向布局）、筛选下拉（全部笔记/仅活跃/仅归档）、关联深度滑块（1-3 度邻居）。工具栏 SHALL 位于图谱画布顶部或侧边，半透明背景不遮挡图谱。

#### Scenario: 聚焦重置按钮
- **WHEN** 用户点击"重置"按钮
- **THEN** 所有固定节点释放，力导向模拟重置，视图缩放到适合所有节点

#### Scenario: 筛选归档笔记
- **WHEN** 用户选择筛选"仅活跃"
- **THEN** 归档笔记节点和相连的边淡出或隐藏

#### Scenario: 关联深度调整
- **WHEN** 用户将关联深度滑块从 2 调整为 1
- **THEN** 仅展示当前选中节点的 1 度邻居，其余节点淡出

### Requirement: 图例
图谱 SHALL 在画布角落显示图例，解释视觉编码：活跃笔记（主题色圆形）、归档笔记（灰色圆形）、显式链接（实线）、AI 推荐关联（amber 虚线）。

#### Scenario: 图例显示
- **WHEN** 图谱页面渲染
- **THEN** 画布左下角或右下角显示图例，半透明背景，不遮挡图谱

### Requirement: 图谱数据 API
系统 SHALL 提供 `GET /api/v1/graph` 端点，返回用户知识库的图谱数据。响应 SHALL 包含 `nodes` 数组（每项含 note_id、title、is_archived、degree、tags）和 `edges` 数组（每项含 source、target、type[explicit|semantic]、weight）。

#### Scenario: 获取图谱数据
- **WHEN** 前端请求 GET /api/v1/graph
- **THEN** 返回当前用户所有笔记的节点数据和关联边数据

#### Scenario: 图谱数据用户隔离
- **WHEN** 用户 A 请求图谱数据
- **THEN** 仅返回用户 A 的笔记节点和关联，不包含其他用户数据
