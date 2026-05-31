# CLI Setup Specification (Delta)

## MODIFIED Requirements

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

## ADDED Requirements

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
