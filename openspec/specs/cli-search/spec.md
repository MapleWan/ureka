## 新增需求（ADDED Requirements）

### Requirement: CLI 搜索命令
CLI SHALL 提供 `ureka search <query>` 命令，向已配置的服务器发送搜索请求，并在终端中显示格式化结果。

#### Scenario: 基本 CLI 搜索
- **WHEN** 用户运行 `ureka search python`
- **THEN** CLI 显示匹配笔记的格式化列表，包含标题、摘要、标签和更新日期

#### Scenario: CLI 搜索缺少查询参数
- **WHEN** 用户运行 `ureka search` 未提供查询参数
- **THEN** CLI 显示错误信息："Error: Missing argument 'QUERY'."

#### Scenario: CLI 搜索无结果
- **WHEN** 用户运行 `ureka search xyznotexist`
- **THEN** CLI 显示"No notes found for 'xyznotexist'"

### Requirement: CLI 搜索遵循服务器配置
CLI 搜索命令 SHALL 使用通过 `ureka setup` 配置的服务器 URL 和 API Key（存储在 `~/.ureka/config`）。

#### Scenario: CLI 搜索使用配置的 API Key
- **WHEN** 用户运行 `ureka search python`
- **THEN** CLI 在请求头中附带 `~/.ureka/config` 中的 API Key

#### Scenario: CLI 搜索在未配置时失败
- **WHEN** 用户在未运行 `ureka setup` 的情况下运行 `ureka search python`
- **THEN** CLI 显示配置缺失的错误信息，并提示运行 `ureka setup`

### Requirement: CLI 搜索输出格式化
CLI 搜索结果 SHALL 使用 rich 表格或面板格式化以提高可读性。每条结果 SHALL 显示笔记标题（加粗）、截断的摘要、匹配标签（彩色 pill）、字数和最后更新时间戳。

#### Scenario: 格式化 CLI 输出
- **WHEN** 搜索返回 3 条匹配笔记
- **THEN** 每条笔记以加粗标题、摘要预览（截断适应终端宽度）、标签 pill、字数和人性化日期格式展示

#### Scenario: CLI 搜索适配终端宽度
- **WHEN** 搜索结果显示在较窄的终端中
- **THEN** 摘要被截断以适应终端宽度，不会出现不自然的换行
