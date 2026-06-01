## 新增需求（ADDED Requirements）

### Requirement: 全文搜索端点
系统 SHALL 提供 `GET /api/v1/search` 端点，接受查询字符串，返回匹配的笔记列表，附带相关性分数和高亮摘要。

#### Scenario: 基本关键词搜索
- **WHEN** 用户发送 `GET /api/v1/search?q=FastAPI`
- **THEN** 响应包含标题、摘要或正文匹配"FastAPI"的笔记分页列表，按相关性排序

#### Scenario: 中文关键词搜索
- **WHEN** 用户发送 `GET /api/v1/search?q=学习笔记`
- **THEN** 响应包含匹配中文关键词"学习笔记"的笔记，分词正确

#### Scenario: 空查询返回错误
- **WHEN** 用户发送 `GET /api/v1/search?q=`
- **THEN** 响应返回 HTTP 422，附带验证错误信息，提示查询参数为必填

#### Scenario: 无结果
- **WHEN** 用户发送 `GET /api/v1/search?q=xyznotexist`
- **THEN** 响应返回 HTTP 200，items 为空列表，total=0

### Requirement: 搜索结果格式
每条搜索结果项 SHALL 包含笔记的 id、标题、高亮摘要（匹配词以 `<mark>` 标签包裹）、标签列表、分类、word_count、created_at 和 updated_at 字段。

#### Scenario: 搜索结果包含高亮摘要
- **WHEN** 笔记内容含"FastAPI is a modern web framework"，用户搜索"FastAPI"
- **THEN** 结果项的 excerpt 字段包含 `<mark>FastAPI</mark>` 包裹匹配词

#### Scenario: 搜索结果包含标签和分类
- **WHEN** 匹配的笔记已分配标签和分类
- **THEN** 搜索结果项包含完整的标签列表和分类对象

### Requirement: 搜索分页
搜索端点 SHALL 支持 `page` 和 `page_size` 查询参数，默认 page=1、page_size=20。响应 SHALL 包含 `items`、`total`、`page` 和 `page_size` 字段。

#### Scenario: 搜索结果第一页
- **WHEN** 用户发送 `GET /api/v1/search?q=python&page=1&page_size=10`
- **THEN** 响应返回最多 10 条结果以及所有匹配笔记的总数

#### Scenario: 搜索结果第二页
- **WHEN** 用户发送 `GET /api/v1/search?q=python&page=2&page_size=10`
- **THEN** 响应返回第 11-20 条结果，total 与第一页相同

### Requirement: 搜索遵循用户隔离
搜索端点 SHALL 仅返回属于当前认证用户的笔记。其他用户的笔记 SHALL 绝对不会出现在搜索结果中。

#### Scenario: 用户搜索范围限定为自有笔记
- **WHEN** 用户 A 搜索"python"
- **THEN** 仅返回用户 A 的包含"python"的笔记；用户 B 的匹配笔记被排除

### Requirement: 搜索默认排除软删除和归档笔记
搜索端点 SHALL 排除 `deleted_at IS NOT NULL` 的笔记。归档笔记 SHALL 默认排除。

#### Scenario: 软删除笔记被排除
- **WHEN** 用户搜索匹配某条软删除笔记的关键词
- **THEN** 该笔记不出现在搜索结果中

#### Scenario: 归档笔记默认排除
- **WHEN** 用户搜索时未使用 include_archived 标志
- **THEN** 归档笔记不出现在搜索结果中

### Requirement: 搜索类型参数预留扩展
搜索端点 SHALL 接受可选的 `type` 查询参数，默认值为 `fulltext`。此参数预留给 Phase 8 中的后续搜索类型（语义搜索、混合搜索）。

#### Scenario: 显式指定全文搜索类型
- **WHEN** 用户发送 `GET /api/v1/search?q=python&type=fulltext`
- **THEN** 系统执行全文 tsvector 搜索（行为与省略 type 参数相同）

### Requirement: 搜索输入验证
搜索端点 SHALL 验证查询参数长度在 1 到 200 个字符之间。

#### Scenario: 查询过长
- **WHEN** 用户发送超过 200 字符的查询字符串
- **THEN** 响应返回 HTTP 422，附带验证错误
