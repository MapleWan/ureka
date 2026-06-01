## ADDED Requirements

### Requirement: CLI discover 命令
CLI SHALL 提供 `ureka discover` 命令，随机邂逅一篇用户笔记。输出 SHALL 包含笔记标题、创建时间、最后编辑时间、遗忘天数、摘要（前 200 字符截断）、标签列表。输出 SHALL 使用 rich 库美化格式。

#### Scenario: discover 命令输出随机笔记
- **WHEN** 用户在终端执行 `ureka discover`
- **THEN** 以 rich Panel 格式输出一篇随机邂逅的笔记信息，包含遗忘天数和摘要

#### Scenario: 知识库为空时的提示
- **WHEN** 用户执行 `ureka discover` 但知识库中无笔记
- **THEN** 输出提示信息"知识库还是空的，快去写第一篇笔记吧！"

#### Scenario: 支持指定返回数量
- **WHEN** 用户执行 `ureka discover --count 3`
- **THEN** 输出 3 篇随机邂逅笔记的列表

### Requirement: CLI rediscover 命令
CLI SHALL 提供 `ureka rediscover` 命令，展示今日发现榜单（3-5 篇混合加权推荐）。输出 SHALL 包含排名序号、笔记标题、遗忘天数、推荐理由标签。使用 rich 表格格式美化输出。

#### Scenario: rediscover 命令输出推荐榜单
- **WHEN** 用户在终端执行 `ureka rediscover`
- **THEN** 以 rich Table 格式输出排名列表：序号、标题、遗忘天数、推荐理由（如"遗忘中的笔记"、"高频标签关联"）

#### Scenario: 不足 3 篇笔记的提示
- **WHEN** 用户笔记少于 3 篇（不足以构建推荐）
- **THEN** 输出提示"笔记数量不足，多写几篇再来发现吧！"

### Requirement: CLI ask 命令
CLI SHALL 提供 `ureka ask "<question>"` 命令，向知识库提问。SHALL 通过 HTTP 调用后端 RAG 对话 API，流式输出 LLM 回答到终端。输出 SHALL 包含引用的笔记来源标注。

#### Scenario: ask 命令流式输出回答
- **WHEN** 用户在终端执行 `ureka ask "什么是Docker Compose？"`
- **THEN** 终端流式输出 AI 回答，token 逐个显示

#### Scenario: ask 命令展示引用来源
- **WHEN** AI 回答包含笔记引用
- **THEN** 回答末尾以 rich Panel 格式列出引用的笔记标题和链接

#### Scenario: 未配置 AI 的提示
- **WHEN** 服务器未配置 AI Provider（AI_API_KEY 为空且无 Ollama）
- **THEN** 输出错误提示"AI 服务未配置，请在设置中配置 AI Provider"

#### Scenario: AI 服务不可用
- **WHEN** AI API 调用失败（网络错误或服务不可用）
- **THEN** 输出友好的错误提示而非堆栈跟踪

### Requirement: CLI 命令注册
`discover`、`rediscover`、`ask` 三个命令 SHALL 注册在 CLI 主入口 `backend/app/cli/main.py` 的 `ureka` 命令组下。所有命令 SHALL 遵循现有的 CLI 代码风格（click 装饰器 + rich 输出）。

#### Scenario: 帮助信息
- **WHEN** 用户执行 `ureka --help`
- **THEN** 帮助输出中包含 discover、rediscover、ask 三个新命令及说明

#### Scenario: 需要认证
- **WHEN** 用户未执行过 `ureka setup` 配置 API Key
- **THEN** 执行 discover/rediscover/ask 命令时提示"请先执行 `ureka setup` 配置服务器连接"
