---
name: enterprise-rag-builder
description: |
  根据自然语言描述自动生成企业级RAG（检索增强生成）系统的完整架构方案、代码和配置。
  
  Use when the user wants to:
  - 搭建/构建/创建一个RAG系统
  - 需要企业级RAG架构设计
  - 想要根据特定需求生成RAG方案（如客服、知识库、文档问答等）
  - 需要选择向量数据库、分块策略、检索算法等
  - 需要RAG系统的代码模板和部署配置
  
  触发词：RAG、检索增强、知识库、向量数据库、文档问答、embedding、向量检索
---

# Enterprise RAG Builder

根据用户自然语言描述，自动生成完整的企业级RAG系统方案。

## 快速开始

1. 理解用户需求（使用场景、数据类型、性能要求）
2. 选择合适的RAG架构模式（见 [references/rag-patterns.md](references/rag-patterns.md)）
3. 选择技术栈（向量数据库、Embedding模型、LLM）
4. 生成完整项目结构和代码
5. 输出部署配置和评估方案

## RAG架构决策流程

### 第一步：需求分析

询问或分析以下维度：

| 维度 | 选项 | 影响 |
|------|------|------|
| **数据类型** | 结构化/非结构化/混合 | 决定预处理方式 |
| **数据规模** | <1万/<100万/<1000万/亿级 | 决定向量数据库选型 |
| **更新频率** | 实时/小时/天/静态 | 决定索引策略 |
| **查询模式** | 精确检索/语义搜索/混合 | 决定检索算法 |
| **延迟要求** | <100ms/<500ms/<1s | 决定架构复杂度 |
| **领域特性** | 通用/医疗/法律/金融 | 决定模型选择 |

### 第二步：架构模式选择

根据需求选择模式（详见 references/rag-patterns.md）：

- **基础RAG (Naive RAG)** - 简单场景，快速验证
- **高级RAG (Advanced RAG)** - 生产环境，需要查询重写、重排序
- **模块化RAG (Modular RAG)** - 复杂场景，需要多路召回、路由

### 第三步：技术栈选型

向量数据库选择（详见 [references/vectordb-guide.md](references/vectordb-guide.md)）：

| 数据库 | 适用场景 | 特点 |
|--------|----------|------|
| Milvus/Zilliz | 大规模企业级 | 分布式、高可用 |
| Pinecone | 快速上线 | 全托管、易用 |
| Weaviate | 多模态 | GraphQL接口 |
| Qdrant | 本地/边缘 | 轻量、Rust实现 |
| Chroma | 原型开发 | 嵌入式、零配置 |
| PGVector | 已有PostgreSQL | 一体化 |

Embedding模型选择：

| 模型 | 维度 | 语言 | 适用场景 |
|------|------|------|----------|
| text-embedding-3-large | 3072 | 多语言 | 通用高质量 |
| bge-large-zh | 1024 | 中文优化 | 中文场景 |
| m3e-base | 768 | 中文 | 轻量中文 |
| multilingual-e5 | 768 | 多语言 | 多语言RAG |

### 第四步：生成项目

使用 `scripts/generate_rag_project.py` 生成完整项目：

```bash
python scripts/generate_rag_project.py --config rag_config.yaml --output ./my-rag-project
```

## 核心组件模板

项目生成包含以下组件：

### 1. 文档处理 (Ingestion)

```
ingestion/
├── loaders/          # 文档加载器（PDF/Word/HTML/等）
├── parsers/          # 内容解析
├── chunkers/         # 分块策略
│   ├── fixed.py      # 固定长度
│   ├── semantic.py   # 语义分块
│   └── hierarchical.py # 层次分块
└── embeddings/       # 向量化
```

### 2. 检索引擎 (Retrieval)

```
retrieval/
├── vector_store.py   # 向量数据库接口
├── search.py         # 检索逻辑
│   ├── dense.py      # 向量检索
│   ├── sparse.py     # 关键词检索（BM25）
│   └── hybrid.py     # 混合检索
├── reranker.py       # 重排序
└── query_rewrite.py  # 查询改写
```

### 3. 生成模块 (Generation)

```
generation/
├── prompt_templates/ # 提示词模板
├── context_builder.py # 上下文构建
└── llm_client.py     # LLM接口
```

### 4. 评估框架 (Evaluation)

```
evaluation/
├── metrics/          # 评估指标
│   ├── retrieval.py  # 检索指标（Recall@K/MRR/NDCG）
│   └── generation.py # 生成指标（Faithfulness/Relevance）
├── test_data/        # 测试数据集
└── benchmark.py      # 基准测试
```

## 使用示例

### 示例1：客服知识库RAG

用户输入：
> "我需要做一个电商客服RAG系统，主要处理退货退款政策、物流查询、商品咨询，数据量大约10万条FAQ，要求响应时间<500ms"

输出方案：
- 架构：Advanced RAG + 查询路由
- 向量库：Qdrant（快速部署）
- Embedding：bge-large-zh（中文优化）
- 检索：混合检索（向量+关键词）+ Cohere重排序
- 分块：语义分块，保留FAQ结构

### 示例2：企业文档知识库

用户输入：
> "内部技术文档检索，包含PDF论文、Markdown文档、Confluence页面，需要支持代码片段检索，数据量约50万页"

输出方案：
- 架构：Modular RAG + 多路召回
- 向量库：Milvus（分布式）
- Embedding：text-embedding-3-large + code-embedding
- 检索：多向量空间（文本+代码）
- 分块：层次分块，保留章节结构

## 配置文件示例

生成的 `rag_config.yaml` 示例：

```yaml
project:
  name: "customer-service-rag"
  version: "1.0.0"

architecture:
  pattern: "advanced"  # naive | advanced | modular
  components:
    - query_rewrite: true
    - multi_retrieval: false
    - reranker: true
    - feedback_loop: false

vector_store:
  provider: "qdrant"
  config:
    host: "localhost"
    port: 6333
    collection_name: "faq_collection"
    vector_size: 1024
    distance: "Cosine"

embedding:
  provider: "local"  # local | openai | cohere
  model: "BAAI/bge-large-zh"
  batch_size: 32
  device: "cuda"

ingestion:
  chunking:
    strategy: "semantic"  # fixed | semantic | hierarchical
    chunk_size: 512
    chunk_overlap: 50
  supported_formats: ["pdf", "docx", "txt", "html"]

retrieval:
  top_k: 10
  hybrid:
    vector_weight: 0.7
    keyword_weight: 0.3
  reranker:
    enabled: true
    model: "BAAI/bge-reranker-large"
    top_n: 5

generation:
  llm:
    provider: "openai"
    model: "gpt-4"
    temperature: 0.1
    max_tokens: 1000
  prompt_template: "customer_service"

evaluation:
  metrics:
    - "retrieval_recall@5"
    - "retrieval_recall@10"
    - "answer_faithfulness"
    - "answer_relevance"
```

## 参考资料

- **RAG架构模式**: [references/rag-patterns.md](references/rag-patterns.md) - Naive/Advanced/Modular RAG详解
- **向量数据库选型**: [references/vectordb-guide.md](references/vectordb-guide.md) - 各数据库对比
- **评估指标**: [references/evaluation-metrics.md](references/evaluation-metrics.md) - RAG系统评估方法
- **最佳实践**: [references/best-practices.md](references/best-practices.md) - 生产环境部署建议

## 生成项目结构

最终生成的项目结构：

```
my-rag-project/
├── config/
│   └── rag_config.yaml
├── src/
│   ├── ingestion/
│   ├── retrieval/
│   ├── generation/
│   └── evaluation/
├── scripts/
│   ├── ingest.py
│   ├── search.py
│   └── evaluate.py
├── tests/
├── docker/
│   └── docker-compose.yml
├── notebooks/
│   └── quickstart.ipynb
├── requirements.txt
└── README.md
```
