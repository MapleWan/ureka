/* ===== Mock Data ===== */
function now() { return new Date(); }
function daysAgo(n) { const d = new Date(); d.setDate(d.getDate() - n); return d; }

const MOCK_NOTES = [
  {
    id: 'n1', title: 'Rust 所有权系统深入理解', excerpt: 'Rust 的所有权系统是其最核心的特性之一。理解所有权、借用和生命周期是写好 Rust 代码的基础。本文从内存管理的历史出发，对比 GC、手动管理和 Rust 的所有权模型...',
    tags: ['rust', 'systems'], isPinned: true, wordCount: 3200, createdAt: daysAgo(2), updatedAt: daysAgo(1), lastViewedAt: daysAgo(1),
    content: `# Rust 所有权系统深入理解

Rust 的所有权系统是其最核心的特性之一。理解所有权、借用和生命周期是写好 Rust 代码的基础。

## 内存管理模型对比

| 方式 | 代表语言 | 优点 | 缺点 |
|------|----------|------|------|
| GC | Go, Java | 安全简单 | 运行时开销 |
| 手动 | C, C++ | 极致性能 | 易出错 |
| 所有权 | Rust | 零开销安全 | 学习曲线陡峭 |

## 核心规则

1. 每个值有且只有一个所有者
2. 所有者离开作用域时值被释放
3. 同一时刻只能有一个可变引用或多个不可变引用

\`\`\`rust
fn main() {
    let s1 = String::from("hello");
    let s2 = s1; // s1 所有权转移给 s2
    // println!("{}", s1); // 编译错误！
    
    let s3 = s2.clone(); // 深拷贝
    println!("{} {}", s2, s3); // OK
}
\`\`\`
`
  },
  {
    id: 'n2', title: 'Kubernetes 调度器源码分析', excerpt: '梳理了 kube-scheduler 的核心调度流程：预选 (Predicate) → 优选 (Priority) → 绑定 (Bind)。重点分析了节点亲和性、Pod 亲和性/反亲和性的实现逻辑...',
    tags: ['kubernetes', 'devops', 'go'], isPinned: false, wordCount: 5600, createdAt: daysAgo(5), updatedAt: daysAgo(5), lastViewedAt: daysAgo(3),
    content: `# Kubernetes 调度器源码分析

kube-scheduler 是 Kubernetes 的核心组件，负责将 Pod 调度到合适的 Node 上。

## 调度流程

\`\`\`
Pod 创建 → Filter → Score → Reserve → Permit → Bind
\`\`\`

## 预选阶段 (Filtering)

检查节点是否满足 Pod 的资源需求等硬约束。
`
  },
  {
    id: 'n3', title: 'PostgreSQL 全文搜索最佳实践', excerpt: '介绍了 PostgreSQL 的全文搜索功能：tsvector、tsquery、GIN 索引的使用。对比了中文分词方案 zhparser 和 jieba，以及实际项目中的性能优化经验...',
    tags: ['database', 'postgresql'], isPinned: false, wordCount: 2800, createdAt: daysAgo(8), updatedAt: daysAgo(7), lastViewedAt: daysAgo(7),
    content: `# PostgreSQL 全文搜索最佳实践

## tsvector 和 tsquery

\`\`\`sql
SELECT to_tsvector('english', 'The quick brown fox') @@ to_tsquery('english', 'quick & fox');
\`\`\`

## GIN 索引

\`\`\`sql
CREATE INDEX idx_fts ON documents USING GIN(to_tsvector('english', content));
\`\`\`
`
  },
  {
    id: 'n4', title: 'React Server Components 深度解析', excerpt: 'RSC 是 React 18 引入的新架构范式。本文讲解了 Server Components 与 Client Components 的区别、序列化边界、以及 Next.js App Router 中的最佳实践...',
    tags: ['react', 'frontend', 'nextjs'], isPinned: true, wordCount: 4100, createdAt: daysAgo(1), updatedAt: daysAgo(1), lastViewedAt: hoursAgo(6),
    content: `# React Server Components 深度解析

RSC 允许组件在服务端运行，直接访问数据库和文件系统。

## Server vs Client

- Server Components: 服务端渲染，不能使用 hooks
- Client Components: 客户端渲染，可以使用 hooks
`
  },
  {
    id: 'n5', title: '设计模式：观察者模式与发布订阅', excerpt: '详细对比了观察者模式 (Observer Pattern) 和发布-订阅模式 (Pub/Sub) 的区别。包含 JavaScript/TypeScript 的实际代码示例，以及在前端状态管理中的应用...',
    tags: ['architecture', 'javascript'], isPinned: false, wordCount: 1900, createdAt: daysAgo(12), updatedAt: daysAgo(12), lastViewedAt: daysAgo(10),
    content: `# 观察者模式 vs 发布订阅
两者常被混淆但本质不同。观察者模式中 Subject 和 Observer 直接耦合；
发布订阅通过 Event Channel 解耦。
`
  },
  {
    id: 'n6', title: 'LLM 应用开发：RAG 系统设计', excerpt: '总结了构建生产级 RAG (Retrieval-Augmented Generation) 系统的关键要素：文档分块策略、Embedding 模型选型、向量数据库对比、重排序 (Re-rank) 和引用追溯...',
    tags: ['ai', 'llm', 'architecture'], isPinned: false, wordCount: 7200, createdAt: daysAgo(3), updatedAt: daysAgo(3), lastViewedAt: daysAgo(2),
    content: `# RAG 系统设计指南

## Chunking 策略

选择合适的 chunk size 是关键。太小丢失上下文，太大影响检索精度。

## Embedding 模型对比

| 模型 | 维度 | 性能 |
|------|------|------|
| text-embedding-3-small | 1536 | 快 |
| text-embedding-3-large | 3072 | 准 |
`
  },
  {
    id: 'n7', title: 'GraphQL vs REST：何时选择哪种 API', excerpt: '从实际项目经验出发，对比两种 API 范式在数据获取效率、类型安全、缓存策略、版本管理等方面的优劣。附决策树帮助你根据场景做出选择...',
    tags: ['architecture', 'api', 'graphql'], isPinned: false, wordCount: 3400, createdAt: daysAgo(15), updatedAt: daysAgo(14), lastViewedAt: daysAgo(14),
    content: `# GraphQL vs REST
选择取决于你的用例：需要灵活查询用 GraphQL，简单 CRUD 用 REST。
`
  },
  {
    id: 'n8', title: 'Python 异步编程：async/await 底层原理', excerpt: '深入剖析 Python asyncio 的事件循环机制、协程调度、Task 管理和 Future 对象。从生成器到原生协程的演进历程，以及 uvloop 的性能优势分析...',
    tags: ['python', 'async'], isPinned: false, wordCount: 4500, createdAt: daysAgo(20), updatedAt: daysAgo(19), lastViewedAt: daysAgo(18),
    content: `# Python 异步编程
\`\`\`python
async def fetch(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            return await resp.json()
\`\`\`
`
  },
  {
    id: 'n9', title: 'WebAssembly 在边缘计算中的应用', excerpt: '探讨了 Wasm 在 CDN Edge、IoT 网关等场景下的优势：冷启动快、安全沙箱、多语言支持。对比了 WasmEdge、wasmtime 等运行时的差异...',
    tags: ['webassembly', 'architecture', 'rust'], isPinned: false, wordCount: 2600, createdAt: daysAgo(30), updatedAt: daysAgo(30), lastViewedAt: daysAgo(25),
    content: `# WebAssembly 边缘计算
Wasm 的轻量级沙箱非常适合边缘场景。
`
  }
];

function hoursAgo(n) { const d = new Date(); d.setHours(d.getHours() - n); return d; }

const MOCK_TAGS = [
  { name: 'rust', color: '#dea584' },
  { name: 'systems', color: '#fc6d26' },
  { name: 'kubernetes', color: '#326ce5' },
  { name: 'devops', color: '#fc6d26' },
  { name: 'go', color: '#00add8' },
  { name: 'database', color: '#336791' },
  { name: 'postgresql', color: '#336791' },
  { name: 'react', color: '#61dafb' },
  { name: 'frontend', color: '#61dafb' },
  { name: 'nextjs', color: '#000' },
  { name: 'architecture', color: '#06b6d4' },
  { name: 'javascript', color: '#f7df1e' },
  { name: 'ai', color: '#8b5cf6' },
  { name: 'llm', color: '#8b5cf6' },
  { name: 'api', color: '#06b6d4' },
  { name: 'graphql', color: '#e535ab' },
  { name: 'python', color: '#3776ab' },
  { name: 'async', color: '#3776ab' },
  { name: 'webassembly', color: '#654ff0' },
];

const MOCK_CATEGORIES = [
  { name: '后端开发', children: ['Rust', 'Go', 'Python'] },
  { name: '前端开发', children: ['React', 'CSS'] },
  { name: '基础设施', children: ['Kubernetes', 'Docker', '数据库'] },
  { name: 'AI & ML', children: ['LLM', 'Embedding'] },
  { name: '架构设计', children: [] },
];

const MOCK_CHAT_SESSIONS = [
  { id: 'c1', title: 'RAG 系统向量数据库选型', date: daysAgo(1), preview: '对比 Milvus、Qdrant、pgvector...' },
  { id: 'c2', title: 'K8s 服务网格方案对比', date: daysAgo(3), preview: 'Istio vs Linkerd vs Cilium...' },
  { id: 'c3', title: 'React 性能优化实践', date: daysAgo(5), preview: 'memo、useMemo、虚拟列表...' },
];

const MOCK_CHAT_MESSAGES = {
  c1: [
    { role: 'user', content: '我在做一个 RAG 系统，向量数据库应该选哪个？数据量大概 100 万条文档。' },
    { role: 'assistant', content: `对于 100 万级别的文档，我推荐以下方案：

**首选：pgvector**（如果已在用 PostgreSQL）
- 零额外部署成本
- 支持与业务数据 JOIN 查询
- IVFFlat 索引在这个量级表现不错

**备选：Qdrant**（如需更高性能）
- 原生 HNSW 索引
- Rust 实现，内存效率高
- 支持过滤 + 向量混合查询

根据你的笔记 *PostgreSQL 全文搜索最佳实践* 和 *LLM 应用开发：RAG 系统设计* 中的分析，如果团队已经熟悉 PostgreSQL，从 pgvector 起步是最务实的选择。` },
  ],
  c2: [
    { role: 'user', content: '帮我对比一下 Istio 和 Cilium 做服务网格的优劣' },
    { role: 'assistant', content: `从架构角度看：

**Istio**
- 功能最全：流量管理、安全、可观测性
- Sidecar 模式，资源开销较大
- 社区最大，生态最成熟

**Cilium**
- 基于 eBPF，无 Sidecar
- 性能更好，延迟更低
- 与 Kubernetes 网络层深度集成
- 功能还在追赶 Istio

建议：新项目优先评估 Cilium，已有 Istio 的集群不必迁移。` },
  ],
  c3: [
    { role: 'user', content: 'React 项目渲染很慢，有哪些优化方向？' },
    { role: 'assistant', content: `根据你的笔记 *React Server Components 深度解析*，建议从以下方向入手：

1. **React.memo + useMemo**：避免不必要的重渲染
2. **虚拟列表**：长列表用 react-window
3. **代码分割**：React.lazy + Suspense
4. **图片优化**：WebP 格式 + 懒加载
5. **RSC**（如果是 Next.js 项目）：将重逻辑移到服务端` },
  ],
};

function generateDiscovery() {
  return {
    rediscover: [
      {
        note: MOCK_NOTES[7],
        reason: '你这篇文章已经 18 天没看过了 —— 但是和你最近在看的 Python 异步内容高度相关',
        date: daysAgo(20),
      },
      {
        note: MOCK_NOTES[5],
        reason: '你对 RAG 的兴趣，与这篇 3 个月前写的 LLM 文章产生了共鸣',
        date: daysAgo(3),
      },
      {
        note: MOCK_NOTES[1],
        reason: '最近你在学习系统编程，这篇 K8s 调度器分析也许能给你新的视角',
        date: daysAgo(5),
      },
    ],
    resonate: [
      { source: MOCK_NOTES[5], related: [MOCK_NOTES[6], MOCK_NOTES[8]], score: 0.89 },
    ],
    serendipity: MOCK_NOTES[4],
  };
}

function formatDate(date) {
  const now = new Date();
  const diff = now - date;
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return '刚刚';
  if (mins < 60) return `${mins} 分钟前`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours} 小时前`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days} 天前`;
  if (days < 30) return `${Math.floor(days / 7)} 周前`;
  return date.toLocaleDateString('zh-CN');
}

function getTagColor(tagName) {
  const t = MOCK_TAGS.find(t => t.name === tagName);
  return t ? t.color : '#666';
}
