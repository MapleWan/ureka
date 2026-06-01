## ADDED Requirements

### Requirement: ChatView 双栏布局
系统 SHALL 提供 ChatView 页面（路由 `/chat`），采用双栏布局：左侧对话列表（固定宽度 260px）+ 右侧聊天区域（自适应剩余宽度）。激活的对话 SHALL 高亮显示。移动端（< 640px）SHALL 仅显示聊天区域，对话列表通过顶部返回按钮切换。

#### Scenario: 桌面端双栏布局
- **WHEN** 视口宽度 >= 640px
- **THEN** 左侧 260px 对话列表 + 右侧聊天区域同时可见

#### Scenario: 移动端单栏布局
- **WHEN** 视口宽度 < 640px
- **THEN** 默认显示聊天区域，顶部有返回按钮可切换到对话列表

#### Scenario: 空对话列表
- **WHEN** 用户还没有任何对话
- **THEN** 左侧列表显示空状态引导"开始与你的知识库对话"

### Requirement: 对话列表
左侧对话列表 SHALL 显示用户的对话会话，按 updated_at 降序排列。每个列表项 SHALL 包含：AI 生成的对话标题、最后一条消息的预览（单行截断）、更新时间（相对时间格式）。顶部 SHALL 有"新建对话"按钮。

#### Scenario: 新建对话
- **WHEN** 用户点击"新建对话"按钮
- **THEN** 创建新对话会话，聊天区域清空，焦点自动进入消息输入框

#### Scenario: 切换对话
- **WHEN** 用户点击对话列表中的某一项
- **THEN** 聊天区域加载该对话的历史消息，WebSocket 连接到该会话

#### Scenario: 对话标题更新
- **WHEN** AI 自动生成对话标题后
- **THEN** 对话列表中对应项的标题从"新对话"更新为 AI 生成的标题

### Requirement: 消息气泡组件
聊天区域 SHALL 使用消息气泡展示对话内容。用户消息 SHALL 右对齐，背景色跟随主题（浅色主题浅灰、暗色主题深灰）。AI 消息 SHALL 左对齐，带有 AI 头像标识。AI 消息中的笔记引用 SHALL 以可点击 pill badge 形式展示在消息底部。

#### Scenario: 用户消息气泡样式
- **WHEN** 用户发送消息
- **THEN** 消息气泡右对齐，背景色与主题一致，显示发送时间

#### Scenario: AI 消息气泡含引用
- **WHEN** AI 回复引用了笔记"CI/CD Pipeline 搭建"
- **THEN** 消息底部显示可点击的 pill badge "📄 CI/CD Pipeline 搭建"，点击跳转到笔记详情

#### Scenario: Markdown 渲染
- **WHEN** AI 回复中包含 Markdown 格式内容（代码块、列表、粗体等）
- **THEN** 消息气泡内正确渲染 Markdown（代码高亮、列表缩进、粗/斜体）

### Requirement: 流式输出动画
AI 消息在接收流式 token 时 SHALL 展示加载动画。在首 token 到达前 SHALL 显示 amber 色脉冲点动画（三个点依次放大缩小）。首 token 到达后 SHALL 切换为逐 token 追加文字，光标闪烁效果。生成完成后 SHALL 移除光标，消息气泡完整展示。

#### Scenario: 等待首 token 时显示脉冲动画
- **WHEN** 用户发送消息后，AI 尚未返回首 token
- **THEN** 聊天区域显示 AI 消息占位气泡，内含三个 amber 色脉冲点

#### Scenario: 流式接收时逐 token 追加
- **WHEN** AI 开始返回 token
- **THEN** 消息气泡内文字逐 token 追加，末尾有闪烁光标

#### Scenario: 生成完成
- **WHEN** 收到 `{"type": "done"}` 消息
- **THEN** 脉冲动画/光标消失，消息气泡展示完整内容，引用 pill badges 渲染

### Requirement: 消息输入框
聊天区域底部 SHALL 有固定定位的消息输入框。输入框 SHALL 支持多行文本（最多 5 行，超出滚动）、Enter 发送（Shift+Enter 换行）。发送按钮 SHALL 在输入为空时禁用。发送中 SHALL 显示加载状态并禁用输入。

#### Scenario: Enter 发送消息
- **WHEN** 用户在输入框中输入文本后按 Enter（不按 Shift）
- **THEN** 消息发送，输入框清空

#### Scenario: Shift+Enter 换行
- **WHEN** 用户在输入框中按 Shift+Enter
- **THEN** 输入框内插入换行符，不发送消息

#### Scenario: 发送中禁用输入
- **WHEN** AI 正在生成回复
- **THEN** 输入框和发送按钮处于禁用状态

### Requirement: 对话历史懒加载
聊天区域 SHALL 支持滚动到顶部时加载更早的消息（无限滚动）。新消息 SHALL 自动滚动到底部。用户手动上滚查看历史时 SHALL 不强制滚到底部（直到用户点击"回到底部"按钮或发送新消息）。

#### Scenario: 上滚加载历史
- **WHEN** 用户滚动到聊天区域顶部
- **THEN** 触发加载更早的历史消息（如果有），加载完成后保持当前滚动位置

#### Scenario: 新消息自动滚动
- **WHEN** 用户处于聊天区域底部附近（距离底部 < 100px），新消息到达
- **THEN** 自动滚动到底部

#### Scenario: 查看历史时不被强制定位
- **WHEN** 用户已向上滚动查看历史消息，新 token 到达
- **THEN** 不强制滚动，但显示浮动的"回到底部"按钮

### Requirement: Chat Store
系统 SHALL 创建 Pinia store `chat.ts`，管理对话状态和 WebSocket 连接。Store SHALL 包含 `sessions`、`currentSessionId`、`messages`、`isStreaming`、`wsConnection` 状态。SHALL 提供 WebSocket 连接管理（connect/disconnect/reconnect）和消息发送方法。

#### Scenario: WebSocket 自动重连
- **WHEN** WebSocket 连接意外断开
- **THEN** store 自动尝试重连（指数退避，最多 5 次），重连期间显示"连接断开，正在重连..."提示

#### Scenario: 切换对话时重新连接
- **WHEN** 用户切换到不同对话
- **THEN** 关闭旧对话的 WebSocket 连接，建立新连接
