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
系统 SHALL 在 `backend/app/cli/utils.py` 实现 HTTP 请求客户端，读取 `~/.ureka/config` 获取 server_url 和 api_key，每次请求自动附加 `Authorization: Bearer <api_key>` 请求头，返回解析后的 JSON 或格式化错误信息。

#### Scenario: API 请求携带认证
- **WHEN** CLI 发起请求到 Server
- **THEN** 请求头包含 `Authorization: Bearer uk_xxx...`
- **AND** `Content-Type: application/json`

#### Scenario: 配置不存在时提示
- **WHEN** `~/.ureka/config` 尚未创建
- **THEN** 提示 "Run 'ureka setup' first to configure" 并退出
