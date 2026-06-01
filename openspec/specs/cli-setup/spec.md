# CLI Setup Specification

## ADDED Requirements

### Requirement: CLI 入口搭建
系统 SHALL 在 `backend/app/cli/main.py` 搭建 Click CLI 入口，提供 `ureka` 命令组，`ureka --help` 显示可用命令列表（setup 等），使用 rich 美化输出。

#### Scenario: CLI 帮助信息
- **WHEN** 执行 `ureka --help`
- **THEN** 显示命令列表，包含 setup 命令及其描述
- **AND** rich 格式美化输出

### Requirement: setup 命令
系统 SHALL 实现 `ureka setup` 命令，交互式引导用户输入 Server URL（默认 http://localhost:8000）和 API Key，配置写入 `~/.ureka/config` JSON 文件。若 API Key 未创建，提示用户先通过 Web UI 创建。

#### Scenario: 首次配置
- **WHEN** 用户执行 `ureka setup`，输入 Server URL 和 API Key
- **THEN** 配置保存到 `~/.ureka/config`，格式为 `{"server_url": "http://localhost:8000", "api_key": "uk_xxx..."}`
- **AND** 显示 "Configuration saved" 成功提示

#### Scenario: 覆盖已有配置
- **WHEN** `~/.ureka/config` 已存在
- **THEN** 提示 "Configuration already exists. Overwrite? (y/n)"
- **AND** 用户确认后覆盖

### Requirement: CLI API 客户端
系统 SHALL 在 `backend/app/cli/utils.py` 实现 HTTP 请求客户端，支持 GET、POST、PUT、DELETE 方法。读取 `~/.ureka/config` 获取 server_url 和 api_key，每次请求自动附加 `Authorization: Bearer <api_key>` 请求头，返回解析后的 JSON 或格式化错误信息。

#### Scenario: API 请求携带认证
- **WHEN** CLI 发起请求到 Server
- **THEN** 请求头包含 `Authorization: Bearer uk_xxx...`
- **AND** `Content-Type: application/json`

#### Scenario: PUT 请求支持
- **WHEN** CLI 发起 PUT 请求（如编辑笔记）
- **THEN** 使用 `requests.put()` 方法发送请求
- **AND** 支持 json_data 请求体

#### Scenario: 配置不存在时提示
- **WHEN** `~/.ureka/config` 尚未创建
- **THEN** 提示 "Run 'ureka setup' first to configure" 并退出

### Requirement: 笔记 CLI 命令
系统 SHALL 在 `backend/app/cli/commands/notes.py` 实现 `ureka notes` 命令组，包含 `new` 和 `edit` 子命令。所有请求通过 api_request 工具与后端 API 通信，使用 rich 美化输出结果。

#### Scenario: 创建笔记
- **WHEN** 用户执行 `ureka notes new "My Note" --content "# Hello"`
- **THEN** CLI 向 POST /api/v1/notes 发送请求
- **AND** 显示 "✓ Created note: My Note" 及笔记 ID

#### Scenario: 编辑笔记
- **WHEN** 用户执行 `ureka notes edit <note_id> --title "Updated"`
- **THEN** CLI 向 PUT /api/v1/notes/{id} 发送请求
- **AND** 显示 "✓ Updated note: Updated"

#### Scenario: 未配置 API Key
- **WHEN** 用户未运行过 `ureka setup`
- **THEN** 提示 "Run 'ureka setup' first to configure" 并退出

### Requirement: 每日笔记 CLI 命令
系统 SHALL 在 `backend/app/cli/commands/daily.py` 实现 `ureka daily` 命令组，支持按日期获取或创建每日笔记。不传参数时使用今天的日期。通过 `$EDITOR` 环境变量指定的编辑器打开编辑内容（与 `ureka notes edit` 模式一致）。

#### Scenario: 打开今天的每日笔记
- **WHEN** 用户执行 `ureka daily`
- **THEN** CLI 向 GET /api/v1/daily?date=<today> 发送请求
- **AND** 若存在则显示内容（rich 格式化）
- **AND** 若不存在则显示 "No daily note for <today>. Create one?"

#### Scenario: 打开指定日期的每日笔记
- **WHEN** 用户执行 `ureka daily 2026-06-01`
- **THEN** CLI 向 GET /api/v1/daily?date=2026-06-01 发送请求
- **AND** 显示该日期的笔记内容

#### Scenario: 编辑每日笔记
- **WHEN** 用户执行 `ureka daily --edit`
- **THEN** CLI 获取笔记内容，打开 `$EDITOR` 进行编辑
- **AND** 保存后通过 PUT /api/v1/daily?date=<date> 更新

#### Scenario: 创建每日笔记
- **WHEN** 用户执行 `ureka daily 2026-06-01 --content "# My Day" --mood happy`
- **THEN** CLI 向 PUT /api/v1/daily?date=2026-06-01 发送请求
- **AND** 显示 "✓ Created daily note for 2026-06-01"

#### Scenario: 未配置 API Key
- **WHEN** 用户未运行过 `ureka setup`
- **THEN** 提示 "Run 'ureka setup' first to configure" 并退出
