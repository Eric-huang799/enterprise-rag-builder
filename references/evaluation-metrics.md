# RAG 评估指标

## 检索质量指标

### 1. 召回率 (Recall@K)

**定义**: 前K个检索结果中包含相关文档的比例

```python
Recall@K = |{相关文档} ∩ {检索结果Top-K}| / |{相关文档}|
```

**计算示例**:
```python
def recall_at_k(retrieved: list, relevant: list, k: int) -> float:
    """
    retrieved: 检索到的文档ID列表（已排序）
    relevant: 相关文档ID集合
    k: 前K个结果
    """
    retrieved_k = set(retrieved[:k])
    relevant_set = set(relevant)
    return len(retrieved_k & relevant_set) / len(relevant_set)

# 示例
retrieved = ["doc1", "doc2", "doc3", "doc4", "doc5"]
relevant = ["doc2", "doc4", "doc6"]

print(recall_at_k(retrieved, relevant, 5))  # 0.67 (2/3)
```

**常用标准**:
- Recall@5: 前5个结果的召回率
- Recall@10: 前10个结果的召回率
- Recall@100: 前100个结果的召回率

---

### 2. 精确率 (Precision@K)

**定义**: 前K个检索结果中相关文档的比例

```python
Precision@K = |{相关文档} ∩ {检索结果Top-K}| / K
```

---

### 3. MRR (Mean Reciprocal Rank)

**定义**: 第一个相关文档排名的倒数平均值

```python
MRR = (1/|Q|) * Σ(1/rank_i)

其中 rank_i 是第i个查询的第一个相关文档排名
```

**计算示例**:
```python
def mrr(retrieved_results: list, relevant_docs: list) -> float:
    """
    retrieved_results: 每个查询的检索结果列表
    relevant_docs: 每个查询的相关文档集合列表
    """
    reciprocal_ranks = []
    for retrieved, relevant in zip(retrieved_results, relevant_docs):
        for rank, doc_id in enumerate(retrieved, 1):
            if doc_id in relevant:
                reciprocal_ranks.append(1.0 / rank)
                break
        else:
            reciprocal_ranks.append(0.0)
    return sum(reciprocal_ranks) / len(reciprocal_ranks)

# 示例
queries = [
    (["doc1", "doc2", "doc3"], {"doc2"}),  # 第一个相关在位置2
    (["doc4", "doc5", "doc6"], {"doc4"}),  # 第一个相关在位置1
]
print(mrr([r for r, _ in queries], [rel for _, rel in queries]))  # (1/2 + 1/1) / 2 = 0.75
```

---

### 4. NDCG (Normalized Discounted Cumulative Gain)

**定义**: 考虑文档相关度等级和位置的加权指标

```python
DCG@K = Σ(relevance_i / log2(i + 1))  # i从1开始
IDCG@K = 按相关度排序的理想DCG
NDCG@K = DCG@K / IDCG@K
```

**适用场景**: 当文档有不同相关度等级时（如0-5分）

---

### 5. 命中率 (Hit Rate)

**定义**: 至少有一个相关文档出现在前K个结果中的查询比例

```python
Hit@K = 命中的查询数 / 总查询数
```

---

## 生成质量指标

### 1. 忠实度 (Faithfulness / Groundedness)

**定义**: 生成答案是否基于检索到的上下文，不包含幻觉

**评估方法**:
```python
# 使用LLM作为评判器
FAITHFULNESS_PROMPT = """
根据以下上下文和答案，判断答案中的每个陈述是否都能从上下文中找到支持。

上下文: {context}
答案: {answer}

对于答案中的每个陈述，输出:
- 陈述: [摘录]
- 支持: [是/否]
- 依据: [上下文中的相关片段]

忠实度 = 支持的陈述数 / 总陈述数
"""
```

**自动评估实现**:
```python
from langchain.evaluation import load_evaluator

evaluator = load_evaluator("faithfulness")
result = evaluator.evaluate_strings(
    prediction="根据文档，退款政策允许30天内退货。",
    reference="我们的退款政策规定，购买后30天内可申请全额退款。",
    input="退货政策是什么？"
)
print(result["score"])  # 0-1之间
```

---

### 2. 答案相关性 (Answer Relevance)

**定义**: 生成答案与问题的相关程度

**评估方法**:
```python
RELEVANCE_PROMPT = """
问题: {question}
答案: {answer}

评估标准:
1. 答案是否直接回答了问题？
2. 答案是否包含无关信息？
3. 答案的完整程度如何？

评分: 1-5分
"""
```

---

### 3. 上下文相关性 (Context Relevance)

**定义**: 检索到的上下文与问题的相关程度

**计算方式**:
```python
# 方法1: 基于Embedding相似度
context_relevance = cosine_similarity(question_embedding, context_embedding)

# 方法2: LLM评估
CONTEXT_RELEVANCE_PROMPT = """
问题: {question}
上下文: {context}

请识别上下文中与回答问题直接相关的句子。
相关句子数 / 总句子数 = 上下文相关性分数
"""
```

---

### 4. 答案正确性 (Answer Correctness)

**定义**: 生成答案与标准答案的一致程度

**评估维度**:
- **语义相似度**: 使用Embedding计算
- **事实一致性**: LLM判断事实是否一致
- **完备性**: 是否包含标准答案的所有要点

```python
def answer_correctness(prediction: str, reference: str) -> dict:
    """综合评估答案正确性"""
    # 1. 语义相似度
    semantic_sim = embedding_similarity(prediction, reference)
    
    # 2. 事实一致性 (使用LLM)
    fact_consistency = llm_evaluate_facts(prediction, reference)
    
    # 3. 完备性
    completeness = check_completeness(prediction, reference)
    
    return {
        "semantic_similarity": semantic_sim,
        "fact_consistency": fact_consistency,
        "completeness": completeness,
        "overall": (semantic_sim + fact_consistency + completeness) / 3
    }
```

---

## RAGAS框架

**RAGAS** 是一个自动化RAG评估框架，提供以下指标：

```python
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_relevancy,
    context_recall
)

# 准备数据集
dataset = Dataset.from_dict({
    "question": ["问题1", "问题2"],
    "answer": ["答案1", "答案2"],
    "contexts": [["上下文1"], ["上下文2"]],
    "ground_truth": ["标准答案1", "标准答案2"]
})

# 评估
results = evaluate(
    dataset,
    metrics=[faithfulness, answer_relevancy, context_relevancy, context_recall]
)

print(results)
# {
#     'faithfulness': 0.85,
#     'answer_relevancy': 0.92,
#     'context_relevancy': 0.78,
#     'context_recall': 0.88
# }
```

---

## 端到端评估

### 1. 人工评估

构建评估数据集（50-100个问题）：
```json
{
  "eval_data": [
    {
      "question": "退货政策是什么？",
      "ground_truth": "购买后30天内可退货",
      "expected_context": ["doc_refund_policy.pdf"],
      "category": "售后政策",
      "difficulty": "easy"
    }
  ]
}
```

人工评分维度（1-5分）:
- 答案准确性
- 答案完整性
- 回答有用性
- 语言自然度

---

### 2. A/B测试

```python
def ab_test(system_a, system_b, test_queries):
    """
    比较两个RAG系统的表现
    """
    results = []
    for query in test_queries:
        answer_a = system_a.query(query)
        answer_b = system_b.query(query)
        
        # 人工或自动评判哪个更好
        winner = judge(query, answer_a, answer_b)
        results.append({
            "query": query,
            "winner": winner,
            "a_latency": answer_a.latency,
            "b_latency": answer_b.latency
        })
    
    win_rate_a = sum(1 for r in results if r["winner"] == "A") / len(results)
    return win_rate_a, results
```

---

### 3. 持续监控指标

生产环境应监控：

| 指标 | 说明 | 告警阈值 |
|------|------|----------|
| P99延迟 | 99%请求的响应时间 | > 2s |
| 检索失败率 | 未找到相关文档的比例 | > 10% |
| LLM错误率 | LLM调用失败比例 | > 1% |
| 用户满意度 | 点赞/点踩比例 | < 80% |
| 问题重复率 | 相同问题比例 | > 30% |

---

## 评估工具

### 开源工具

1. **RAGAS** - 自动化RAG评估
   ```bash
   pip install ragas
   ```

2. **TruLens** - RAG可解释性评估
   ```bash
   pip install trulens-eval
   ```

3. **LlamaIndex Evals** - 集成在LlamaIndex中的评估
   ```python
   from llama_index.evaluation import BatchEvalRunner
   ```

4. **ARES** - 无需标注数据的RAG评估
   ```bash
   pip install ares-ai
   ```

### 评估流程建议

```
1. 构建评估数据集（人工标注50-100条）
      ↓
2. 离线评估（每次迭代后运行）
   - 检索指标: Recall@10, MRR
   - 生成指标: Faithfulness, Relevance
      ↓
3. 人工抽检（每周抽100条）
      ↓
4. A/B测试（重大变更时）
      ↓
5. 线上监控（实时）
```
