# Notes UI Editor Specification (Delta)

## ADDED Requirements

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
