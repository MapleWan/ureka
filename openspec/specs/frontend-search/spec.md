## 新增需求（ADDED Requirements）

### Requirement: Ctrl+K 唤起全局搜索弹层
系统 SHALL 提供一个全局搜索弹层（模态框），当用户从应用任意位置按下 Ctrl+K（macOS 为 Cmd+K）时出现。弹层 SHALL 包含一个搜索输入框，打开时自动获取焦点。

#### Scenario: Ctrl+K 打开搜索弹层
- **WHEN** 用户在任意页面按下 Ctrl+K（macOS 为 Cmd+K）
- **THEN** 模态弹层出现，搜索输入框已聚焦并准备输入

#### Scenario: Esc 关闭搜索弹层
- **WHEN** 用户在搜索弹层打开时按下 Escape
- **THEN** 弹层关闭，焦点返回到之前的元素

#### Scenario: 点击外部区域关闭弹层
- **WHEN** 用户点击搜索弹层外的背景遮罩区域
- **THEN** 弹层关闭

### Requirement: 输入即搜并带防抖
搜索弹层 SHALL 在用户输入时执行 API 搜索请求，防抖 300ms 以避免过多 API 调用。结果 SHALL 随查询变化增量更新。

#### Scenario: 输入触发防抖搜索
- **WHEN** 用户在搜索输入框中输入"pyt"
- **THEN** 在 300ms 无进一步输入后，发送查询"pyt"的搜索 API 请求

#### Scenario: 快速输入取消前一次请求
- **WHEN** 用户快速输入"python"（每次击键间隔小于 300ms）
- **THEN** 仅对最终查询"python"发送一次搜索请求

### Requirement: 搜索结果键盘导航
搜索弹层 SHALL 支持键盘导航：↑（上）和 ↓（下）在结果项之间移动选择，Enter 打开选中的笔记，Esc 关闭弹层。

#### Scenario: 方向键选择
- **WHEN** 搜索结果已显示，用户按下 ↓
- **THEN** 选择高亮移动到下一个结果项

#### Scenario: Enter 打开选中笔记
- **WHEN** 某个搜索结果被高亮选中，用户按下 Enter
- **THEN** 弹层关闭，应用导航到该笔记的编辑页面

### Requirement: 弹层中搜索结果展示
弹层中的每条搜索结果 SHALL 显示笔记标题、高亮摘要（`<mark>` 标签渲染为视觉高亮）、匹配的标签以及最后更新日期。

#### Scenario: 搜索结果卡片渲染
- **WHEN** 搜索"python"返回结果
- **THEN** 每条结果卡片显示笔记标题、"python"视觉高亮的摘要、相关标签和更新日期

#### Scenario: 空结果提示
- **WHEN** 搜索返回零条结果
- **THEN** 弹层显示友好的空状态提示，如"未找到与 '<query>' 相关的笔记"

### Requirement: 搜索结果页
系统 SHALL 在 `/search?q=<query>` 提供完整搜索结果页，以与笔记列表页类似的卡片网格布局展示所有匹配笔记，并带关键词高亮。

#### Scenario: 导航到完整搜索结果页
- **WHEN** 用户提交搜索或从弹层点击"查看全部结果"
- **THEN** 应用导航到 `/search?q=<query>`，展示所有匹配笔记的分页卡片网格

#### Scenario: 搜索结果页分页
- **WHEN** 搜索结果超过一页
- **THEN** 分页控件出现在搜索结果页底部

### Requirement: 侧边栏快捷搜索
侧边栏 SHALL 包含一个搜索输入框。当用户输入查询后按下 Enter，应用 SHALL 导航到携带该查询的搜索结果页。

#### Scenario: 侧边栏搜索跳转到结果页
- **WHEN** 用户在侧边栏搜索输入框输入"docker"并按下 Enter
- **THEN** 应用导航到 `/search?q=docker` 展示搜索结果

#### Scenario: 侧边栏搜索聚焦时打开弹层
- **WHEN** 用户点击或聚焦侧边栏搜索输入框
- **THEN** 全局搜索弹层（Ctrl+K 模态框）打开，提供更丰富的搜索体验

### Requirement: 搜索 Store 状态管理
前端 SHALL 包含一个 Pinia 搜索 store（`stores/search.ts`），管理搜索查询、结果、加载状态、错误状态和搜索历史（最近 10 条查询存储在 localStorage 中）。

#### Scenario: 搜索历史持久化
- **WHEN** 用户执行搜索"python"
- **THEN** "python"被添加到 localStorage 中搜索历史的顶部，最多保留 10 条记录

#### Scenario: 搜索过程中的加载状态
- **WHEN** 搜索请求正在发送
- **THEN** 搜索弹层的结果区域显示加载指示器（骨架屏或旋转动画）
