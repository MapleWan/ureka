# Notes UI List Specification

## Requirements

### Requirement: 笔记列表页布局
系统 SHALL 在 `/notes` 路由展示笔记列表页，采用响应式卡片网格布局：移动端（<640px）1 列、平板（640-1024px）2 列、桌面（≥1024px）3 列。页面顶部包含工具栏：过滤切换按钮、排序下拉、新建按钮。

#### Scenario: 桌面端访问列表
- **WHEN** 用户在 ≥1024px 宽的浏览器访问 /notes
- **THEN** 笔记卡片以 3 列网格排列，卡片间距 16px

#### Scenario: 空列表状态
- **WHEN** 用户没有任何笔记
- **THEN** 显示友好的空状态提示："还没有笔记，点击「新建」开始记录"
- **AND** 新建按钮可见且可用

#### Scenario: 加载状态
- **WHEN** 笔记数据正在从 API 加载
- **THEN** 显示骨架屏或加载指示器

### Requirement: 笔记卡片组件
系统 SHALL 实现 NoteCard 组件，展示笔记的标题（单行截断）、摘要（最多 2 行截断）、标签 pills（关联标签的彩色标签条）、更新时间和字数。置顶笔记 SHALL 有视觉区分（如 pin 图标或特殊 border）。点击卡片导航到 `/notes/{id}` 编辑器页面。

#### Scenario: 笔记卡片展示
- **WHEN** 列表页渲染一个包含标题、内容、标签、时间的笔记
- **THEN** 卡片显示标题（单行省略号截断）
- **AND** 摘要最多 2 行（CSS line-clamp）
- **AND** 标签以彩色 pills 展示在摘要下方（最多显示 3 个，超出显示 "+N"）
- **AND** 底部显示格式化的更新时间和字数

#### Scenario: 无标签笔记卡片
- **WHEN** 列表页渲染一个无标签的笔记
- **THEN** 卡片不显示标签区域

#### Scenario: 点击卡片导航
- **WHEN** 用户点击笔记卡片
- **THEN** 浏览器导航到 `/notes/{id}`

### Requirement: 过滤与排序工具栏
系统 SHALL 提供过滤和排序控件：All/Pinned 切换按钮、标签过滤下拉（列出用户所有标签，选中后按标签过滤）、排序下拉菜单（最近更新/创建时间/标题）、新建笔记按钮。切换过滤或排序时 SHALL 即时重新加载列表。

#### Scenario: 切换到置顶过滤
- **WHEN** 用户点击 "Pinned" 过滤按钮
- **THEN** 列表仅显示置顶笔记
- **AND** 过滤按钮高亮显示激活状态

#### Scenario: 按标签过滤
- **WHEN** 用户从标签过滤下拉选择一个标签
- **THEN** 列表仅显示关联该标签的笔记
- **AND** URL 参数更新为 `?tag_id=xxx`

#### Scenario: 切换排序方式
- **WHEN** 用户从排序下拉选择 "按创建时间"
- **THEN** 列表按 created_at 升序重排
- **AND** URL 参数更新为 `?sort=created_at`

#### Scenario: 点击新建按钮
- **WHEN** 用户点击 "+ New" 按钮
- **THEN** 导航到 `/notes/new`，进入编辑器创建模式

### Requirement: 分页组件
系统 SHALL 实现 Pagination 组件，显示当前页码 + 总页数 + 上一页/下一页按钮。第一页时上一页按钮 disabled，最后一页时下一页按钮 disabled。超过 7 页时使用省略号截断中间页码。

#### Scenario: 基本分页导航
- **WHEN** 笔记总数为 100，每页 20 条
- **THEN** 显示 5 页，用户可点击页码切换

#### Scenario: 边界禁用
- **WHEN** 当前为第 1 页
- **THEN** "上一页" 按钮 disabled

### Requirement: Notes Store 状态管理
系统 SHALL 实现 Pinia notes store，管理笔记列表的全局状态：notes 数组、total 总数、当前 page/pageSize、sort 排序、pinned 过滤、tagId 过滤（可选标签 ID）、loading 加载状态。提供 fetchNotes、deleteNote、togglePin、toggleArchive、setTagFilter、clearTagFilter 操作。

#### Scenario: 初始化加载
- **WHEN** NoteListView 组件 mounted
- **THEN** notes store 调用 fetchNotes() 从 API 获取笔记列表
- **AND** loading 状态在请求期间为 true，完成后为 false

#### Scenario: 按标签过滤
- **WHEN** 用户调用 setTagFilter(tagId)
- **THEN** store 设置 tagId 过滤参数，重新 fetchNotes 并传递 tag_id 参数

#### Scenario: 删除后刷新
- **WHEN** 用户删除一个笔记
- **THEN** store 调用 API delete，成功后重新 fetchNotes 刷新列表
