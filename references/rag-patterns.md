# RAG 架构模式详解

## 1. 基础RAG (Naive RAG)

### 架构图
```
User Query → Embedding → Vector Search → Top-K Chunks → LLM Prompt → Answer
```

### 适用场景
- 概念验证/原型开发
- 数据量较小（<1万文档）
- 简单问答场景
- 快速上线需求

### 核心流程
1. 文档分块 → Embedding → 存入向量库
2. 查询向量化 → 相似度检索 → 取Top-K
3. 上下文 + 查询 → LLM → 生成答案

### 局限性
- 查询理解能力弱
- 检索结果质量不稳定
- 无法处理复杂查询
- 容易产生幻觉

---

## 2. 高级RAG (Advanced RAG)

### 架构图
```
User Query → Query Rewrite → Multi-Strategy Retrieval → Rerank → Filter → LLM → Answer
                     ↓              ↓
              Query Expansion   Hybrid Search (Dense + Sparse)
              Hypothetical Doc  Multi-Index
```

### 增强技术

#### 2.1 查询优化 (Query Enhancement)

**查询重写 (Query Rewriting)**
```python
# 将模糊查询改写成明确、完整的查询
"公司的退货政策" → "请问贵公司的退货退款政策是什么？包括退货期限、条件和流程。"
```

**查询扩展 (Query Expansion)**
```python
# 使用LLM生成多个相关查询
原始: "如何重置密码"
扩展: [
    "忘记密码怎么找回",
    "密码重置链接在哪里",
    "重置密码需要多长时间"
]
```

**假设性文档嵌入 (HyDE)**
```python
# 用LLM先生成假设答案，再检索相似真实文档
query → LLM生成假设答案 → Embedding → 检索真实文档
```

#### 2.2 检索优化

**混合检索 (Hybrid Search)**
```python
# 结合向量相似度和关键词匹配
final_score = α * vector_score + (1-α) * bm25_score
```

**多路召回 (Multi-Index Retrieval)**
- 不同分块策略的索引
- 摘要索引 + 详细内容索引
- 父文档索引 + 子块索引

#### 2.3 重排序 (Reranking)

**两阶段检索**
1. 召回阶段：快速检索Top-100
2. 精排阶段：精确模型重排序Top-5

**常用重排序模型**
- Cohere Rerank
- BGE-Reranker
- Cross-encoder

---

## 3. 模块化RAG (Modular RAG)

### 架构图
```
                    ┌─→ Web Search Module
User Query → Router ┼─→ SQL Database Module
                    ┼─→ Vector DB Module
                    └─→ API Tool Module
                              ↓
                    ┌─────────────────┐
                    │  Fusion / Merge │
                    └─────────────────┘
                              ↓
                    ┌─────────────────┐
                    │  Memory Module  │
                    └─────────────────┘
                              ↓
                         LLM → Answer
```

### 核心模块

#### 3.1 路由模块 (Router)
根据查询类型选择处理路径：
```python
def route_query(query: str) -> Module:
    if is_realtime_query(query):  # "今天天气"
        return WebSearchModule()
    elif is_structured_query(query):  # "上个月销售额"
        return SQLModule()
    elif is_coding_query(query):  # "Python dict排序"
        return CodeSearchModule()
    else:
        return VectorSearchModule()
```

#### 3.2 多路召回与融合

**RAG-Fusion**
```python
# 1. 生成多个查询
queries = generate_sub_queries(original_query)

# 2. 并行检索
results = [retrieve(q) for q in queries]

# 3. 融合排序（Reciprocal Rank Fusion）
final_ranking = reciprocal_rank_fusion(results)
```

**多向量空间**
- 文本向量空间
- 代码向量空间
- 表格向量空间
- 图像向量空间

#### 3.3 主动检索 (Active RAG)

**迭代检索**
```
Loop:
  1. 生成部分答案
  2. 检测知识缺口
  3. 生成检索查询
  4. 获取新文档
  5. 继续生成
Until: 答案完整或达到最大迭代次数
```

**Self-RAG**
- 生成过程中自我反思
- 判断是否需要检索
- 判断检索结果是否有用
- 判断生成内容是否准确

#### 3.4 记忆模块

**短期记忆**
- 对话历史上下文
- 多轮对话状态

**长期记忆**
- 用户偏好学习
- 常见查询缓存
- 反馈记录

---

## 4. 架构选型决策树

```
数据规模?
├── < 1万文档 → Naive RAG (快速验证)
├── 1万-100万 → Advanced RAG (生产推荐)
└── > 100万 → Modular RAG (大规模)

查询复杂度?
├── 简单事实查询 → Naive/Advanced
├── 需要多步推理 → Advanced + Chain-of-Thought
├── 跨数据源查询 → Modular RAG
└── 实时信息需求 → Modular + Web Search

延迟要求?
├── < 100ms → 简化架构，预计算
├── < 500ms → Advanced RAG (标准)
└── < 1s → Modular RAG (复杂处理)
```

---

## 5. 模式演进路径

推荐从简单到复杂的演进：

```
Naive RAG 
    ↓ (添加查询重写)
Naive RAG + Query Rewrite
    ↓ (添加重排序)
Advanced RAG (Basic)
    ↓ (添加混合检索)
Advanced RAG (Hybrid)
    ↓ (添加多路召回)
Advanced RAG (Multi-Index)
    ↓ (模块化拆分)
Modular RAG
```

每个阶段都应该有完整的评估指标来验证改进效果。
