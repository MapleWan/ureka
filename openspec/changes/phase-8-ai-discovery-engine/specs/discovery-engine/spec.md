## ADDED Requirements

### Requirement: 今日重发现 API
系统 SHALL 提供 `GET /api/v1/discovery/rediscover` 端点，返回 3-5 篇混合加权推荐的笔记。推荐算法 SHALL 综合考虑时间衰减（`decay_score = base_score × e^(-λ × days)`，λ 可配置，默认 0.01）和笔记元数据信号（置顶加权、字数加权、标签丰富度加权）。返回的笔记 SHALL 按综合分数降序排列。

#### Scenario: 今日重发现返回混合推荐
- **WHEN** 用户访问今日重发现 API
- **THEN** 响应返回 3-5 篇推荐笔记，包含遗忘天数、综合评分、推荐理由标签（如"遗忘中的笔记"、"高频标签关联"、"曾经的置顶"）

#### Scenario: 最近笔记不出现在重发现中
- **WHEN** 笔记在过去 3 天内被创建或编辑
- **THEN** 该笔记不出现在今日重发现结果中（太近的笔记无需"重发现"）

#### Scenario: 空知识库返回空列表
- **WHEN** 用户没有任何笔记
- **THEN** 响应返回 HTTP 200，items 为空列表，附带提示信息

### Requirement: 灵感共振 API
系统 SHALL 提供 `GET /api/v1/discovery/resonate?note_id={note_id}` 端点，返回与指定笔记语义相似的 Top-K 笔记。SHALL 基于 cosine 相似度检索，过滤掉 3 个月内创建/编辑的笔记，优先推荐久远但相关的笔记。默认 K=5。

#### Scenario: 灵感共振返回语义相似笔记
- **WHEN** 用户正在编辑一篇关于"Docker 部署"的笔记，请求灵感共振
- **THEN** 返回语义上相关的旧笔记（如"CI/CD Pipeline 搭建"、"DevOps 工具链"），附带相似度分数和最后编辑时间

#### Scenario: 排除近期笔记
- **WHEN** 存在一篇 2 个月前创建的语义相似笔记和一篇 1 周前创建的语义相似笔记
- **THEN** 1 周前的笔记被过滤，2 个月前的笔记被推荐

#### Scenario: 笔记无 embedding 时返回空
- **WHEN** 指定笔记尚未生成 embedding
- **THEN** 响应返回 HTTP 200，items 为空列表，附带"Embedding 生成中，请稍后再试"提示

### Requirement: 随机邂逅 API
系统 SHALL 提供 `GET /api/v1/discovery/random` 端点，返回一篇加权随机的笔记。加权策略 SHALL 使旧笔记被选中的概率更高（`weight = 1 + log(1 + days_since_edit)`）。支持 `count` 参数一次返回多篇（默认 1，最大 5）。

#### Scenario: 随机邂逅返回加权随机笔记
- **WHEN** 用户请求随机邂逅
- **THEN** 返回一篇笔记，越久未编辑的笔记越可能被选中，响应包含笔记元数据和"已遗忘 X 天"提示

#### Scenario: 连续请求不返回相同笔记
- **WHEN** 用户在短时间内多次请求随机邂逅
- **THEN** 系统 SHALL 在 session 内避免返回重复笔记（基于 Redis 记录近期已返回的笔记 ID）

### Requirement: 多信号融合排序
系统 SHALL 实现多信号融合排序算法。最终推荐分数 SHALL 为：`score = α·cosine_sim + β·jaccard_tag + γ·(1/(1+bfs_distance))`，默认权重 α=0.5, β=0.3, γ=0.2，权重可通过配置调整。

#### Scenario: 向量相似度计算
- **WHEN** 计算两篇笔记的语义相似度
- **THEN** 使用笔记 embedding 的 cosine 相似度作为语义信号（范围 0-1）

#### Scenario: 标签共现 Jaccard 相似度
- **WHEN** 笔记 A 有标签 [python, web, fastapi]，笔记 B 有标签 [python, api, rest]
- **THEN** Jaccard 相似度 = |{python}| / |{python, web, fastapi, api, rest}| = 1/5 = 0.2

#### Scenario: 链接拓扑距离
- **WHEN** 笔记 A 显式链接到笔记 B（BFS 距离=1），笔记 C 链接到笔记 D，笔记 D 链接到笔记 A（C 到 A 的 BFS 距离=2）
- **THEN** A-B 的拓扑分数 = 1/(1+1) = 0.5；A-C 的拓扑分数 = 1/(1+2) = 0.33

#### Scenario: 融合排序综合优于单信号
- **WHEN** 查询触发多信号融合排序
- **THEN** 结果排序与单独使用任一信号（仅语义/仅标签/仅链接）不同，综合排序在人工评估中更相关

### Requirement: 发现引擎 Service
系统 SHALL 创建 `discovery_service.py`，封装四种发现模式的业务逻辑。所有发现 API SHALL 通过 DiscoveryService 访问数据，确保用户隔离和权限检查。

#### Scenario: DiscoveryService 统一入口
- **WHEN** 任何发现 API 端点被调用
- **THEN** 请求通过 DiscoveryService 处理，自动注入 user_id 进行数据隔离
