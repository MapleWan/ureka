# Notes UI Editor Specification

## Requirements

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

### Requirement: 标题输入
系统 SHALL 提供无边框标题输入框，字体大小 28px、font-weight 700、letter-spacing -0.5px，placeholder 为 "Untitled"。

#### Scenario: 输入标题
- **WHEN** 用户在标题输入框中输入文字
- **THEN** 文字以 28px/700 样式显示
- **AND** 编辑器标记为 dirty

### Requirement: Markdown 编辑与预览
系统 SHALL 提供编辑/预览双模式。编辑模式为全宽 textarea，等宽字体，支持 Markdown 语法输入。预览模式使用 marked.js 渲染 Markdown 为 HTML。模式切换通过工具栏按钮触发。

#### Scenario: 编辑 Markdown
- **WHEN** 用户在 textarea 中输入 `# Heading\n\n**bold text**`
- **THEN** 内容实时绑定到 editor store

#### Scenario: 预览 Markdown
- **WHEN** 用户点击预览切换按钮
- **THEN** textarea 隐藏，显示渲染后的 HTML（h1 标题 + 粗体文字）
- **AND** 预览区域样式匹配设计系统（代码块、引用块等）

#### Scenario: 切换回编辑
- **WHEN** 用户在预览模式点击编辑切换按钮
- **THEN** 预览隐藏，textarea 重新显示，内容不变

### Requirement: 保存笔记
系统 SHALL 支持通过保存按钮和 `Ctrl+S` / `Cmd+S` 键盘快捷键触发保存。创建模式保存后导航替换为 `/notes/{new_id}`（URL 从 `/notes/new` 变为 `/notes/{id}`）。保存期间按钮显示 loading 状态。

#### Scenario: 通过按钮保存
- **WHEN** 用户点击保存按钮
- **THEN** isSaving 为 true，按钮显示 "Saving..."
- **AND** 保存成功后清除 localStorage 草稿
- **AND** 保存失败显示错误提示（toast）

#### Scenario: 快捷键保存
- **WHEN** 用户按下 Ctrl+S（Windows/Linux）或 Cmd+S（Mac）
- **THEN** 触发保存（同点击保存按钮）
- **AND** 阻止浏览器默认保存行为

#### Scenario: 新建笔记保存后 URL 变更
- **WHEN** 用户在创建模式下保存成功
- **THEN** URL 从 `/notes/new` 替换为 `/notes/{new_id}`

### Requirement: 草稿自动保存
系统 SHALL 每 30 秒将编辑器中的 title 和 content 自动保存到 localStorage（key: `ureka_draft`）。仅在 isDirty 为 true 时执行。离开页面或保存成功后清除草稿。下次进入创建模式时自动恢复草稿。

#### Scenario: 自动保存草稿
- **WHEN** 编辑器中内容有修改（isDirty=true），30 秒计时器触发
- **THEN** title 和 content 序列化到 localStorage

#### Scenario: 草稿恢复
- **WHEN** 用户上次在创建模式下编辑了内容但未保存，重新导航到 `/notes/new`
- **THEN** 编辑器恢复上次的 title 和 content

#### Scenario: 离开页面保护
- **WHEN** 编辑器内容有修改且未保存，用户尝试关闭标签页
- **THEN** 浏览器显示 "有未保存的更改" 确认对话框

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

### Requirement: 编辑器图片拖拽上传
系统 SHALL 在笔记编辑器中支持拖拽图片文件到正文编辑区，自动上传到服务端并在光标位置插入 Markdown 图片语法 `![filename](download-url)`。上传期间显示进度状态（如 textarea 中临时显示 "Uploading..."）。支持同时拖拽多个图片文件，每个独立上传并插入。

#### Scenario: 拖拽单个图片
- **WHEN** 用户将 `photo.png` 拖拽到编辑器 textarea
- **THEN** textarea 光标位置插入 `![photo.png](/api/v1/attachments/{id}/download)` 并换行
- **AND** 图片已上传至服务端

#### Scenario: 拖拽多个图片
- **WHEN** 用户同时拖拽 3 个图片文件到编辑器
- **THEN** 每个图片独立上传并插入独立的 Markdown 图片语法
- **AND** 图片之间以换行分隔

#### Scenario: 拖拽非图片文件
- **WHEN** 用户拖拽 PDF 文件到编辑器
- **THEN** 文件上传成功但不在编辑区插入内容
- **AND** 附件自动关联当前笔记
- **AND** 附件列表中显示新上传的文件

### Requirement: 编辑器粘贴图片上传
系统 SHALL 在笔记编辑器中监听 paste 事件，当剪贴板包含图片时自动上传并插入 Markdown 图片语法。纯文本粘贴行为不变。

#### Scenario: 粘贴剪贴板图片
- **WHEN** 用户在编辑器 textarea 中按下 Ctrl+V（或 Cmd+V），剪贴板包含图片数据
- **THEN** 图片上传至服务端
- **AND** textarea 光标位置插入 `![image](url)` Markdown 语法
- **AND** 不触发浏览器默认粘贴行为（针对图片）

#### Scenario: 粘贴纯文本
- **WHEN** 用户在编辑器 textarea 中按下 Ctrl+V，剪贴板仅包含纯文本
- **THEN** 文本正常粘贴到光标位置
- **AND** 不触发上传逻辑

### Requirement: 右侧面板附件展示
系统 SHALL 在编辑器右侧面板中实现附件列表区域，展示当前笔记关联的附件。每个附件条目显示：文件类型图标（图片/PDF/文本）、原始文件名、文件大小（人类可读如 "2.3 MB"）、删除按钮。附件条目可点击下载。空状态显示引导文案。

#### Scenario: 展示关联附件
- **WHEN** 当前笔记关联了 2 个附件
- **THEN** 右侧面板附件区显示 2 个附件条目
- **AND** 每个条目含类型图标、原始文件名、大小

#### Scenario: 附件空状态
- **WHEN** 当前笔记没有关联附件
- **THEN** 附件区显示空状态提示："No attachments. Drag & drop or paste images to add."

#### Scenario: 删除附件
- **WHEN** 用户点击附件条目的删除按钮
- **THEN** 弹出确认对话框
- **AND** 确认后附件被删除，列表刷新

#### Scenario: 下载附件
- **WHEN** 用户点击附件条目（非删除按钮区域）
- **THEN** 触发浏览器下载该附件文件
