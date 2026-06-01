# Attachments UI Specification

## ADDED Requirements

### Requirement: 编辑器拖拽上传图片
系统 SHALL 在笔记编辑器中支持拖拽图片文件到编辑区，自动上传并插入 Markdown 图片语法 `![alt](url)`。上传前显示进度指示，上传成功后自动替换为最终 URL。支持多个文件同时拖拽。

#### Scenario: 拖拽单个图片上传
- **WHEN** 用户将 `photo.png` 文件拖拽到编辑器正文 textarea
- **THEN** textarea 中自动插入 `![photo.png](/api/v1/attachments/{id}/download)` 并换行
- **AND** 上传期间显示短暂的 loading 提示

#### Scenario: 拖拽多个图片上传
- **WHEN** 用户同时拖拽 3 个图片文件到编辑器
- **THEN** 每个图片依次上传并插入独立的 Markdown 图片语法
- **AND** 图片之间以换行分隔

#### Scenario: 拖拽非图片文件
- **WHEN** 用户拖拽 PDF 或 ZIP 文件到编辑器
- **THEN** 文件上传但不插入图片语法
- **AND** 附件自动关联当前笔记

### Requirement: 编辑器粘贴图片上传
系统 SHALL 在笔记编辑器中支持 Ctrl+V/Cmd+V 粘贴剪贴板中的图片，自动上传并插入 Markdown 图片语法。

#### Scenario: 粘贴剪贴板图片
- **WHEN** 用户在编辑器 textarea 中按下 Ctrl+V（或 Cmd+V），剪贴板包含图片
- **THEN** 图片被上传
- **AND** textarea 中光标位置插入 `![image](url)` Markdown 语法
- **AND** 如果剪贴板同时包含文本和图片，仅上传图片

#### Scenario: 粘贴纯文本
- **WHEN** 用户在编辑器 textarea 中按下 Ctrl+V，剪贴板仅包含文本
- **THEN** 文本正常粘贴，不触发上传逻辑

### Requirement: 附件列表组件
系统 SHALL 在编辑器右侧面板中实现附件列表组件，展示当前笔记关联的附件。每个附件显示文件名、类型图标、文件大小（人类可读格式）和删除按钮。空列表时显示空状态提示。

#### Scenario: 显示附件列表
- **WHEN** 当前笔记关联了 3 个附件
- **THEN** 右侧面板附件区域显示 3 个附件条目
- **AND** 每个条目显示文件名（原始名）、大小（如 "2.3 MB"）、类型图标

#### Scenario: 空附件列表
- **WHEN** 当前笔记无关联附件
- **THEN** 右侧面板附件区域显示空状态：如 "No attachments. Drag & drop or paste images to add."

#### Scenario: 从附件列表删除附件
- **WHEN** 用户点击附件条目旁的删除按钮
- **THEN** 弹出确认对话框
- **AND** 确认后附件被删除并从列表移除

#### Scenario: 点击附件下载
- **WHEN** 用户点击附件条目
- **THEN** 触发浏览器下载该附件

### Requirement: Attachments Store
系统 SHALL 实现 Pinia `attachmentsStore`，管理附件状态：`uploadFile(file, noteId?)`、`fetchAttachments(noteId)`、`deleteAttachment(id)`、`currentAttachments` 状态。上传需处理 loading 和 error 状态。

#### Scenario: 上传文件成功
- **WHEN** `uploadFile` 被调用且上传成功
- **THEN** `currentAttachments` 数组新增该附件
- **AND** uploading 状态从 true 恢复为 false

#### Scenario: 上传文件失败
- **WHEN** `uploadFile` 被调用但网络错误
- **THEN** error 状态包含错误信息
- **AND** 通过 Toast 通知用户上传失败

#### Scenario: 加载附件列表
- **WHEN** `fetchAttachments(noteId)` 被调用
- **THEN** `currentAttachments` 更新为返回的附件数组
- **AND** 加载期间 loading 为 true
