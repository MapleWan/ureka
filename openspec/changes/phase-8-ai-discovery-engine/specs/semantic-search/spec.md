## ADDED Requirements

### Requirement: 语义搜索端点
系统 SHALL 提供 `POST /api/v1/search/semantic` 端点，接受查询文本，将查询向量化后通过 pgvector cosine 相似度检索 Top-K 语义相关笔记。请求体 SHALL 包含 `query`（必填，1-500 字符）和可选 `top_k`（默认 10，最大 50）参数。

#### Scenario: 语义搜索返回相关结果
- **WHEN** 用户发送 `POST /api/v1/search/semantic` with `{"query": "如何优化数据库查询性能"}`
- **THEN** 响应返回语义上与"数据库性能优化"相关的笔记列表（即使笔记中不包含精确关键词），按 cosine 相似度降序排列

#### Scenario: 语义搜索结果包含相似度分数
- **WHEN** 语义搜索返回结果
- **THEN** 每条结果包含 `similarity_score` 字段（0-1 之间的浮点数）

#### Scenario: 空查询返回错误
- **WHEN** 用户发送 `POST /api/v1/search/semantic` with `{"query": ""}`
- **THEN** 响应返回 HTTP 422，提示查询参数为必填

#### Scenario: 查询文本过长返回错误
- **WHEN** 用户发送超过 500 字符的查询文本
- **THEN** 响应返回 HTTP 422，附带验证错误

### Requirement: 语义搜索用户隔离
语义搜索 SHALL 仅返回属于当前认证用户的笔记。其他用户的笔记 SHALL 绝对不会出现在语义搜索结果中。

#### Scenario: 语义搜索范围限定为自有笔记
- **WHEN** 用户 A 执行语义搜索
- **THEN** 仅返回用户 A 的笔记的语义匹配结果

### Requirement: 语义搜索排除软删除和归档笔记
语义搜索 SHALL 排除 `deleted_at IS NOT NULL` 的笔记。归档笔记 SHALL 默认排除，除非请求中显式设置 `include_archived=true`。

#### Scenario: 软删除笔记不出现在语义搜索中
- **WHEN** 某条匹配的笔记已被软删除
- **THEN** 该笔记不出现在语义搜索结果中

### Requirement: 混合搜索融合
系统 SHALL 提供 `POST /api/v1/search/hybrid` 端点，融合全文搜索和语义搜索结果。SHALL 使用 Reciprocal Rank Fusion (RRF) 算法，`RRF_score = Σ 1/(k + rank_i)`，k=60。单个结果在全文和语义搜索中的 rank 分别计算 RRF 贡献后求和排序。

#### Scenario: 混合搜索返回融合排序结果
- **WHEN** 用户发送 `POST /api/v1/search/hybrid` with `{"query": "python 异步编程"}`
- **THEN** 响应返回全文和语义搜索的融合排序结果，同时匹配精确关键词和语义相关内容的笔记靠前

#### Scenario: 混合搜索结果包含搜索类型标注
- **WHEN** 混合搜索返回结果
- **THEN** 每条结果包含 `match_types` 字段，标注该笔记在哪些搜索中被匹配（如 `["fulltext", "semantic"]`）

### Requirement: 搜索 Service 扩展
`search_service.py` SHALL 新增 `semantic_search()` 和 `hybrid_search()` 方法，与现有 `fulltext_search()` 方法平行。SHALL 提供统一的 `SearchService` 接口供 API 层调用。

#### Scenario: SearchService 统一入口
- **WHEN** API 层调用 `search_service.search(query, type="hybrid", user_id=...)`
- **THEN** SearchService 根据 type 参数路由到对应搜索方法并返回统一格式结果
