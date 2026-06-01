# Daily Notes UI Specification

## ADDED Requirements

### Requirement: 每日笔记页面布局
系统 SHALL 在 `/daily` 和 `/daily/:date` 路由展示完整每日笔记页面。页面包含：顶部日期导航栏（前一天 / 日期显示 / 后一天 / 今天按钮）、Markdown 编辑/预览双模式编辑区、心情选择器、AI 摘要区域（占位）。缺省日期为今天。

#### Scenario: 无日期参数访问
- **WHEN** 用户导航到 `/daily`
- **THEN** 页面使用今天的日期加载或显示空编辑器
- **AND** 日期导航栏显示今天的日期

#### Scenario: 指定日期访问
- **WHEN** 用户导航到 `/daily/2026-06-01`
- **THEN** 页面加载该日期的每日笔记（如存在）
- **AND** 日期导航栏显示 "2026-06-01"

#### Scenario: 加载已有每日笔记
- **WHEN** 用户导航到某天该日有笔记
- **THEN** 编辑器加载 content，心情选择器显示对应心情
- **AND** 加载期间显示骨架屏

#### Scenario: 加载空日期
- **WHEN** 用户导航到某天该日无笔记
- **THEN** 编辑器显示空白，等待用户输入

### Requirement: 日期导航组件
系统 SHALL 在 `components/daily/DateNavigator.vue` 中实现日期导航组件。包含：前一天按钮（←）、当前日期显示、后一天按钮（→）、今天按钮。点击前后按钮改变日期并滚动更新页面内容。底部显示简化的月历（本月日期网格），有笔记的日期用圆点标记。

#### Scenario: 点击前一天
- **WHEN** 用户在 2026-06-01 的每日笔记页面点击前一天按钮
- **THEN** URL 更新为 `/daily/2026-05-31`
- **AND** 编辑器加载 2026-05-31 的笔记（如存在）

#### Scenario: 点击今天按钮
- **WHEN** 用户在历史日期的每日笔记页面点击今天按钮
- **THEN** URL 更新为 `/daily`（或 `/daily/YYYY-MM-DD` 其中 YYYY-MM-DD 为今天）
- **AND** 导航到今天的每日笔记

#### Scenario: 月历指示器
- **WHEN** 当前月为 2026 年 6 月，用户有笔记的日期为 1 日、3 日、15 日
- **THEN** 月历中 1、3、15 日下方显示 accent 色圆点标记
- **AND** 无笔记的日期显示为普通文本
- **AND** 当前选中日期有视觉高亮

### Requirement: 心情选择器
系统 SHALL 在每日笔记页面提供心情选择器，允许用户从预设心情列表中选择或取消选择。心情选项包括：happy（😊）、neutral（😐）、sad（😢）、excited（🎉）、tired（😴）、anxious（😰）。选择心情后随 PUT 保存。

#### Scenario: 选择心情
- **WHEN** 用户点击心情选择器中的 😊 按钮
- **THEN** 😊 高亮选中，mood 值设为 "happy"
- **AND** 编辑器标记为 dirty

#### Scenario: 取消选择心情
- **WHEN** 用户再次点击已选中的心情按钮
- **THEN** 该心情取消选中，mood 值设为 null

#### Scenario: 切换心情
- **WHEN** 用户选中 😊 后点击 😢
- **THEN** 选中切换到 😢，mood 值从 "happy" 变为 "sad"

### Requirement: 每日笔记编辑器
系统 SHALL 在每日笔记页面中提供 Markdown 编辑/预览双模式编辑器（复用现有编辑/预览切换模式）。编辑区使用与笔记编辑器一致的样式。支持 `Ctrl+S`/`Cmd+S` 快捷键保存。

#### Scenario: 编辑每日笔记
- **WHEN** 用户在每日笔记编辑器中输入内容
- **THEN** 内容实时绑定到编辑器状态
- **AND** 页面标记为 dirty

#### Scenario: 保存每日笔记
- **WHEN** 用户按下 Ctrl+S 或点击保存按钮
- **THEN** 内容通过 PUT /api/v1/daily?date=YYYY-MM-DD 保存
- **AND** 保存成功后 dirty 标记清除
- **AND** 保存失败显示错误 Toast

### Requirement: Daily Notes Store
系统 SHALL 实现 Pinia `dailyNotesStore`，管理每日笔记状态：`currentDate`、`currentNote`、`isLoading`、`isDirty`、`loadNote(date)`、`saveNote(content, mood)`、`fetchCalendar(month)`、`calendarDates`。提供 `navigateTo(date)` 方法更改当前日期。

#### Scenario: 加载笔记
- **WHEN** `loadNote('2026-06-01')` 被调用
- **THEN** `currentDate` 设为提供的日期
- **AND** `currentNote` 填充为 API 返回的笔记或 null
- **AND** `isLoading` 在加载期间为 true

#### Scenario: 保存笔记
- **WHEN** `saveNote('# Journal', 'happy')` 被调用
- **THEN** 通过 API 保存并更新 `currentNote`
- **AND** `isDirty` 重置为 false

#### Scenario: 加载月度日历
- **WHEN** `fetchCalendar('2026-06')` 被调用
- **THEN** `calendarDates` 更新为当月有笔记的日期数组
