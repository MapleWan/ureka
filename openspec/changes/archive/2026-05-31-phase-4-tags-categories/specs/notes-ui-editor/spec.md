# Notes UI Editor — Delta Specification

## MODIFIED Requirements

### Requirement: 编辑器页面布局
系统 SHALL 在 `/notes/:id` 路由展示笔记编辑器。当 `:id` 为 `new` 时进入创建模式（空白编辑器），否则从 API 加载已有笔记进入编辑模式。页面包含：顶部栏（返回按钮 + 保存按钮 + 预览切换）、标题输入区、正文编辑/预览区、右侧面板（标签选择器 + 分类选择器 + 附件列表 + 反向链接 + AI 灵感共振占位）。右侧面板默认展开，可折叠。

#### Scenario: 创建新笔记
- **WHEN** 用户导航到 `/notes/new`
- **THEN** 编辑器显示空白标题输入框（placeholder: "Untitled"）和空白编辑区
- **AND** 如有 localStorage 草稿，自动恢复
- **AND** 右侧面板标签选择器为空，分类选择器为空

#### Scenario: 编辑已有笔记
- **WHEN** 用户导航到 `/notes/{existing_id}`
- **THEN** 编辑器加载笔记的 title 和 content
- **AND** 右侧面板标签选择器显示当前标签，分类选择器显示当前分类
- **AND** 加载期间显示加载状态

#### Scenario: 笔记不存在
- **WHEN** 用户导航到 `/notes/{nonexistent_id}`
- **THEN** 显示 "Note not found" 错误状态

### Requirement: Editor Store 状态管理
系统 SHALL 实现 Pinia editor store，管理编辑器状态：noteId、title、content、isDirty、isSaving、selectedTags（当前选中标签列表）、selectedCategoryId（当前选中分类 ID）。提供 loadNote（加载已有笔记，含标签和分类）、resetForNew（重置并恢复草稿）、save（保存到服务端，含 tag_ids 和 category_id）、markDirty、startAutoSave、stopAutoSave、addTag、removeTag、setCategory 操作和方法。

#### Scenario: dirty 追踪
- **WHEN** 用户修改标题、内容、标签或分类
- **THEN** isDirty 自动设为 true
- **AND** 修改后的内容与加载时不同时保持 true

#### Scenario: 添加标签
- **WHEN** 用户在右侧面板标签选择器中添加一个标签
- **THEN** editor store 的 selectedTags 更新
- **AND** isDirty 设为 true

#### Scenario: 选择分类
- **WHEN** 用户在右侧面板分类选择器中选择一个分类
- **THEN** editor store 的 selectedCategoryId 更新
- **AND** isDirty 设为 true
