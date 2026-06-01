## MODIFIED Requirements

### Requirement: 搜索类型参数预留扩展
搜索端点 SHALL 接受可选的 `type` 查询参数，可选值为 `fulltext`（默认）、`semantic`、`hybrid`。当 type=semantic 时，SHALL 将查询转发到语义搜索 Pipeline（POST /api/v1/search/semantic 的等效逻辑）。当 type=hybrid 时，SHALL 执行全文+语义混合搜索并以 RRF 融合排序返回。

#### Scenario: 通过 GET 参数触发语义搜索
- **WHEN** 用户发送 `GET /api/v1/search?q=python异步编程&type=semantic`
- **THEN** 系统执行语义搜索，返回语义相关的笔记列表

#### Scenario: 通过 GET 参数触发混合搜索
- **WHEN** 用户发送 `GET /api/v1/search?q=docker部署&type=hybrid`
- **THEN** 系统执行全文+语义混合搜索，返回 RRF 融合排序结果

#### Scenario: 语义搜索需要 embedding 就绪
- **WHEN** 用户使用 type=semantic 但笔记 embedding 尚未生成完成
- **THEN** 返回 HTTP 200，但结果可能为空或不完整（embedding 生成中的笔记不参与语义搜索）
