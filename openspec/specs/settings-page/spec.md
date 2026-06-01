## ADDED Requirements

### Requirement: 设置页布局
系统 SHALL 在 SettingsView 中实现分栏或标签页布局，包含以下设置区域：
- **个人信息**：修改用户名、邮箱、密码
- **偏好设置**：AI 模型选择、界面语言、主题偏好、每日发现开关
- **API Key 管理**：API Key 列表、创建新 Key（展示明文）、吊销确认

#### Scenario: 设置页导航
- **WHEN** 用户进入设置页
- **THEN** 左侧显示设置分类导航（个人信息/偏好设置/API Key），右侧显示对应设置表单
- **AND** 默认选中"个人信息"

### Requirement: 个人信息编辑
系统 SHALL 在"个人信息"设置区域提供修改用户名、邮箱和密码的表单。修改用户名和邮箱调用 `PUT /api/v1/users/me`，修改密码调用 `PUT /api/v1/users/me/password`（需输入当前密码和新密码）。

#### Scenario: 修改密码
- **WHEN** 用户输入当前密码、新密码、确认新密码并提交
- **THEN** 调用密码修改 API
- **AND** 成功后显示 "密码已更新" Toast
- **AND** 输入框清空

#### Scenario: 密码确认不匹配
- **WHEN** 新密码与确认密码不一致
- **THEN** 显示表单验证错误 "两次输入的密码不一致"
- **AND** 不发送 API 请求

### Requirement: 偏好设置
系统 SHALL 在"偏好设置"区域提供以下配置项的表单：
- AI 模型选择（下拉：OpenAI GPT-4o / OpenAI GPT-4o-mini / Ollama 本地模型）
- 界面语言（中文/English）
- 每日发现开关（开启/关闭每日随机发现推送）
- 默认笔记排序（按更新时间 / 按创建时间 / 按标题）

配置通过 `PUT /api/v1/users/me/preferences` 保存，与 `user_preferences` 表同步。

#### Scenario: 修改偏好即时生效
- **WHEN** 用户修改语言为 English 并保存
- **THEN** Toast 显示 "Preferences saved"
- **AND** 界面语言切换为英文

### Requirement: API Key 管理面板
系统 SHALL 在"API Key"设置区域展示当前用户的所有 API Key 列表（名称、前缀、创建时间、最后使用时间、状态）。提供"创建新 Key"按钮和吊销按钮。创建新 Key 时在弹窗中展示完整明文 Key，并提示"此 Key 仅显示一次，请妥善保管"。吊销 Key 时弹出二次确认。

#### Scenario: 创建新 API Key
- **WHEN** 用户点击"创建新 Key"，输入名称和可选的过期天数，点击确认
- **THEN** 调用 `POST /api/v1/users/me/api-keys`
- **AND** 弹窗中展示完整明文 Key（`uk_xxxxxxxx...`）和复制按钮
- **AND** 关闭弹窗后列表中新增该 Key（仅显示前缀）

#### Scenario: 吊销 API Key
- **WHEN** 用户点击某 Key 的吊销按钮
- **THEN** 弹出确认对话框 "吊销后该 Key 将立即失效，不可恢复"
- **AND** 用户确认后调用 `DELETE /api/v1/users/me/api-keys/{id}`
- **AND** 列表中该 Key 状态变为"已吊销"
