## 新增需求（ADDED Requirements）

### Requirement: 笔记支持全文搜索索引
系统 SHALL 在 `notes` 表维护一个 PostgreSQL tsvector 列（`search_vector`），对 `title`、`excerpt` 和 `content` 字段的分词内容建立索引。每次笔记创建或标题/内容变更时，tsvector SHALL 同步更新。

#### Scenario: 创建笔记时触发索引
- **WHEN** 创建一篇标题为"我的学习笔记"、内容为"今天学习了FastAPI框架"的新笔记
- **THEN** `search_vector` 列被填充为标题、摘要和正文的 jieba 分词 token

#### Scenario: 更新笔记时刷新索引
- **WHEN** 通过 PUT /api/v1/notes/{id} 更新笔记的标题或内容
- **THEN** `search_vector` 列被重新生成以反映新内容

#### Scenario: 软删除的笔记不参与搜索
- **WHEN** 笔记被软删除（设置 deleted_at）
- **THEN** 该笔记被排除在所有搜索查询之外，无论其 search_vector 内容如何

### Requirement: GIN 索引支持快速搜索检索
系统 SHALL 在 `notes.search_vector` 列上创建 GIN（通用倒排索引），以支持 100ms 以下的全文搜索查询。

#### Scenario: 搜索查询使用 GIN 索引
- **WHEN** 对 notes 表执行全文搜索查询
- **THEN** 查询计划（EXPLAIN ANALYZE）显示对 `search_vector` 的 GIN 索引扫描

### Requirement: 使用 jieba 进行中文分词
系统 SHALL 使用 jieba 作为中文文本分词库。在构建 tsvector 之前，笔记文本 SHALL 由 jieba 进行分词，生成空格分隔的词语 token。SHALL 使用 PostgreSQL 的 `simple` 文本搜索配置，保留所有 token 而不进行词干提取。

#### Scenario: 中文句子被正确分词
- **WHEN** 笔记内容为"我爱自然语言处理"
- **THEN** jieba 在 tsvector 转换前将其分词为类似"我 爱 自然语言 处理"的 token 序列

#### Scenario: 中英混合文本可搜索
- **WHEN** 笔记内容为"学习 Python async/await 模式"
- **THEN** 中文 token（"学习"、"模式"）和英文 token（"Python"、"async/await"）均被索引并可搜索

### Requirement: 相关性加权排序
系统 SHALL 按加权重要性对搜索结果排序：标题匹配权重 3×、摘要匹配权重 2×、正文匹配权重 1×。SHALL 通过在 tsvector 输入中重复 token 来实现（A 值加权）。

#### Scenario: 标题匹配排在正文匹配之前
- **WHEN** 用户搜索"FastAPI"
- **THEN** 标题中含"FastAPI"的笔记排在仅在正文中含"FastAPI"的笔记之前（其他条件相同）

#### Scenario: 精确词组匹配排在部分匹配之前
- **WHEN** 用户搜索"机器学习"
- **THEN** 包含精确词组"机器学习"的笔记排在仅包含"机器"或"学习"单个词的笔记之前
