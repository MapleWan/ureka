## ADDED Requirements

### Requirement: ureka serve 命令
系统 SHALL 实现 `ureka serve` 命令，启动 Web 服务。支持 `--host`（默认 0.0.0.0）、`--port`（默认 8000）、`--reload`（开发模式热重载，默认 false）参数。使用 uvicorn 启动 FastAPI 应用，日志使用 rich 格式化输出。

#### Scenario: 启动 Web 服务
- **WHEN** 用户执行 `ureka serve`
- **THEN** uvicorn 启动，监听 `0.0.0.0:8000`
- **AND** 控制台输出 rich 格式的启动信息（服务地址、API 文档地址、数据库连接状态）

#### Scenario: 开发模式启动
- **WHEN** 用户执行 `ureka serve --reload`
- **THEN** uvicorn 以 reload 模式启动
- **AND** 代码修改后自动重启服务

### Requirement: ureka export 命令
系统 SHALL 实现 `ureka export` 命令，支持导出用户知识库数据。支持以下选项：
- `--format markdown`：将所有笔记导出为 Markdown 文件，打包为 tar.gz
- `--format json`：将所有笔记导出为 JSON 文件
- `--output <path>`：指定输出路径（默认当前目录）
- `--tag <tag_name>`：仅导出指定标签的笔记
- `--category <category_name>`：仅导出指定分类的笔记

#### Scenario: 导出 Markdown 格式
- **WHEN** 用户执行 `ureka export --format markdown --output ./backup`
- **THEN** 生成 `./backup/ureka-export-<timestamp>.tar.gz` 文件
- **AND** 压缩包内包含所有笔记的 `.md` 文件，保留目录结构（分类/标签名称作为子目录）
- **AND** 控制台显示导出进度和最终文件路径

#### Scenario: 按标签过滤导出
- **WHEN** 用户执行 `ureka export --tag "python"`
- **THEN** 仅导出标记为 "python" 的笔记

#### Scenario: 导出 JSON 格式
- **WHEN** 用户执行 `ureka export --format json`
- **THEN** 生成 JSON 文件，包含笔记元数据和内容
