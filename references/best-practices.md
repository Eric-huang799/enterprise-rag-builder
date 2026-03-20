# 企业级RAG最佳实践

## 1. 文档处理最佳实践

### 1.1 分块策略选择

| 策略 | 适用场景 | 优点 | 缺点 |
|------|----------|------|------|
| **固定长度** | 通用场景 | 简单、均匀 | 可能切断语义 |
| **语义分块** | 质量优先 | 保持语义完整 | 计算成本高 |
| **递归分块** | 层次文档 | 多粒度索引 | 存储翻倍 |
| **代理分块** | 复杂文档 | 智能边界 | 依赖模型质量 |

**推荐做法**:
```python
# 层次化分块（推荐）
class HierarchicalChunker:
    def chunk(self, document):
        # L1: 章节级 (父节点)
        sections = split_by_headers(document)
        
        # L2: 段落级 (子节点)
        for section in sections:
            chunks = semantic_split(section.content, max_size=512)
            for chunk in chunks:
                chunk.parent_id = section.id
                yield chunk
```

### 1.2 元数据设计

每个chunk应包含：
```python
{
    "id": "chunk_uuid",
    "content": "文本内容",
    "embedding": [0.1, 0.2, ...],
    "metadata": {
        # 文档级元数据
        "doc_id": "doc_001",
        "doc_title": "退货政策",
        "doc_source": "policy/return.md",
        "doc_version": "v2.1",
        "doc_created_at": "2024-01-15",
        
        # 块级元数据
        "chunk_index": 5,
        "chunk_total": 20,
        "parent_id": "section_1",
        "header_path": ["售后政策", "退货流程"],
        
        # 检索辅助
        "doc_type": "policy",  # policy/faq/article
        "category": "售后",
        "keywords": ["退货", "退款"],
        "language": "zh"
    }
}
```

### 1.3 增量更新策略

```python
class IncrementalIndexer:
    def update(self, documents):
        for doc in documents:
            # 1. 检查文档是否已存在
            existing = self.vector_store.get_by_doc_id(doc.id)
            
            if existing:
                # 2. 计算内容hash，判断是否有变化
                if self.compute_hash(doc) != existing.hash:
                    # 3. 删除旧chunks
                    self.vector_store.delete_by_doc_id(doc.id)
                    # 4. 重新索引
                    self.index_document(doc)
            else:
                # 新文档
                self.index_document(doc)
```

---

## 2. 检索优化最佳实践

### 2.1 混合检索配置

```python
class HybridRetriever:
    def __init__(self, vector_weight=0.7, keyword_weight=0.3):
        self.vector_weight = vector_weight
        self.keyword_weight = keyword_weight
    
    def retrieve(self, query, top_k=10):
        # 并行执行两种检索
        vector_results = self.vector_search(query, top_k=50)
        keyword_results = self.bm25_search(query, top_k=50)
        
        # RRF融合
        fused = self.reciprocal_rank_fusion(
            vector_results, 
            keyword_results,
            k=60  # RRF常数
        )
        
        return fused[:top_k]
    
    def reciprocal_rank_fusion(self, results_a, results_b, k=60):
        """RRF融合算法"""
        scores = defaultdict(float)
        
        for rank, doc in enumerate(results_a):
            scores[doc.id] += 1.0 / (k + rank + 1)
        
        for rank, doc in enumerate(results_b):
            scores[doc.id] += 1.0 / (k + rank + 1)
        
        # 按分数排序
        return sorted(scores.items(), key=lambda x: x[1], reverse=True)
```

### 2.2 查询预处理流水线

```python
class QueryPipeline:
    def __init__(self):
        self.steps = [
            QueryExpansion(),      # 查询扩展
            QueryRewrite(),        # 查询重写
            IntentClassifier(),    # 意图识别
            QueryRouter()          # 路由选择
        ]
    
    def process(self, query):
        context = {"original": query}
        
        for step in self.steps:
            query, context = step.run(query, context)
        
        return query, context
```

### 2.3 两阶段检索

```python
class TwoStageRetriever:
    def retrieve(self, query, final_k=5):
        # 第一阶段: 快速召回（向量检索）
        candidates = self.vector_search(query, top_k=100)
        
        # 第二阶段: 精确重排（Cross-encoder）
        pairs = [(query, doc.content) for doc in candidates]
        scores = self.reranker.predict(pairs)
        
        # 排序并返回Top-K
        ranked = sorted(
            zip(candidates, scores),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [doc for doc, _ in ranked[:final_k]]
```

---

## 3. 生成优化最佳实践

### 3.1 上下文压缩

```python
class ContextCompressor:
    def compress(self, query, documents, max_tokens=2000):
        # 方法1: 基于相关性的句子选择
        sentences = []
        for doc in documents:
            for sent in doc.sentences:
                relevance = self.compute_relevance(query, sent)
                sentences.append((sent, relevance, doc.id))
        
        # 按相关性排序，选择直到达到token限制
        sentences.sort(key=lambda x: x[1], reverse=True)
        
        selected = []
        total_tokens = 0
        for sent, _, doc_id in sentences:
            tokens = self.count_tokens(sent)
            if total_tokens + tokens > max_tokens:
                break
            selected.append((sent, doc_id))
            total_tokens += tokens
        
        # 按原文顺序重组
        selected.sort(key=lambda x: x[0].index)
        return selected
```

### 3.2 提示词工程

**基础模板**:
```python
RAG_PROMPT = """基于以下参考信息回答问题。如果参考信息不足以回答问题，请明确说明"根据现有信息无法回答"。

参考信息：
{context}

用户问题：{question}

请按以下格式回答：
1. 直接回答（2-3句话）
2. 详细说明（如需要）
3. 引用来源（标注来源文档）

回答："""
```

**高级模板（带思维链）**:
```python
COT_RAG_PROMPT = """你是一个专业的客服助手。请按以下步骤回答：

步骤1：分析用户问题，识别关键信息需求
步骤2：从参考信息中找出相关内容
步骤3：综合信息，形成答案
步骤4：验证答案是否准确、完整

参考信息：
{context}

用户问题：{question}

请用中文回答，并在最后标注信息来源。"""
```

### 3.3 引用溯源

```python
def format_answer_with_citations(answer, documents):
    """在答案中添加引用标记"""
    # 使用LLM识别答案中的事实并匹配来源
    citations = []
    
    for fact in extract_facts(answer):
        source = find_best_match(fact, documents)
        if source:
            citations.append({
                "fact": fact,
                "source": source.metadata["doc_title"],
                "page": source.metadata.get("page", "N/A")
            })
    
    # 添加引用标记
    formatted_answer = add_citation_markers(answer, citations)
    
    # 添加参考列表
    references = format_references(citations)
    
    return f"{formatted_answer}\n\n参考来源：\n{references}"
```

---

## 4. 生产环境部署

### 4.1 Docker Compose配置

```yaml
version: '3.8'

services:
  # 向量数据库
  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
    volumes:
      - qdrant_storage:/qdrant/storage
    restart: unless-stopped

  # Embedding服务
  embedding:
    build: ./embedding-service
    ports:
      - "8080:8080"
    environment:
      - MODEL_NAME=BAAI/bge-large-zh
      - DEVICE=cuda
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    restart: unless-stopped

  # RAG API服务
  rag-api:
    build: ./rag-api
    ports:
      - "8000:8000"
    environment:
      - VECTOR_DB_URL=http://qdrant:6333
      - EMBEDDING_URL=http://embedding:8080
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    depends_on:
      - qdrant
      - embedding
    restart: unless-stopped

  # 监控
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"

volumes:
  qdrant_storage:
```

### 4.2 高可用架构

```
                    ┌─→ Embedding Service (Replica 1)
User → Load Balancer ┼─→ Embedding Service (Replica 2)
                    └─→ Embedding Service (Replica 3)
                              ↓
                    ┌─→ Vector DB (Primary)
                    └─→ Vector DB (Replica)
                              ↓
                         LLM API
```

### 4.3 缓存策略

```python
import redis
from functools import wraps

class RAGCache:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.embedding_cache_ttl = 3600  # 1小时
        self.query_cache_ttl = 300       # 5分钟
    
    def cache_embedding(self, func):
        """缓存Embedding结果"""
        @wraps(func)
        def wrapper(text):
            key = f"emb:{hash(text)}"
            cached = self.redis.get(key)
            if cached:
                return json.loads(cached)
            
            result = func(text)
            self.redis.setex(key, self.embedding_cache_ttl, json.dumps(result))
            return result
        return wrapper
    
    def cache_query(self, func):
        """缓存查询结果（语义缓存）"""
        @wraps(func)
        def wrapper(query):
            # 检查相似查询缓存
            similar_queries = self.find_similar_queries(query)
            for sq, answer in similar_queries:
                if self.semantic_similarity(query, sq) > 0.95:
                    return answer
            
            result = func(query)
            self.redis.setex(
                f"query:{hash(query)}", 
                self.query_cache_ttl, 
                json.dumps(result)
            )
            return result
        return wrapper
```

---

## 5. 安全与合规

### 5.1 输入过滤

```python
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

class InputSanitizer:
    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()
        
        # 敏感词列表
        self.blocked_keywords = ["密码", "身份证", "银行卡"]
    
    def sanitize(self, text):
        # 1. PII检测与脱敏
        results = self.analyzer.analyze(text=text, language='zh')
        anonymized = self.anonymizer.anonymize(text=text, analyzer_results=results)
        
        # 2. 敏感词检查
        for keyword in self.blocked_keywords:
            if keyword in text:
                return None, f"检测到敏感信息: {keyword}"
        
        # 3. 注入攻击检查
        if self.detect_prompt_injection(text):
            return None, "检测到潜在的提示词注入攻击"
        
        return anonymized.text, None
```

### 5.2 访问控制

```python
class DocumentACL:
    def check_access(self, user, document):
        """检查用户是否有权限访问文档"""
        user_roles = user.roles
        doc_acl = document.metadata.get("acl", {})
        
        # 检查角色权限
        allowed_roles = doc_acl.get("roles", [])
        if any(role in allowed_roles for role in user_roles):
            return True
        
        # 检查用户白名单
        allowed_users = doc_acl.get("users", [])
        if user.id in allowed_users:
            return True
        
        return False
    
    def filter_results(self, user, results):
        """过滤用户无权查看的结果"""
        return [r for r in results if self.check_access(user, r)]
```

---

## 6. 监控与运维

### 6.1 关键指标监控

```python
from prometheus_client import Counter, Histogram, Gauge

# 定义指标
REQUEST_COUNT = Counter('rag_requests_total', 'Total requests', ['endpoint'])
REQUEST_LATENCY = Histogram('rag_request_duration_seconds', 'Request latency')
RETRIEVAL_RECALL = Gauge('rag_retrieval_recall', 'Retrieval recall rate')
FAITHFULNESS_SCORE = Gauge('rag_faithfulness', 'Answer faithfulness')

class MetricsMiddleware:
    async def __call__(self, request, call_next):
        start_time = time.time()
        
        response = await call_next(request)
        
        # 记录指标
        REQUEST_COUNT.labels(endpoint=request.url.path).inc()
        REQUEST_LATENCY.observe(time.time() - start_time)
        
        return response
```

### 6.2 日志规范

```python
import structlog

logger = structlog.get_logger()

def log_query(query, context, answer, metrics):
    logger.info(
        "rag_query_processed",
        query_hash=hash(query),
        query_length=len(query),
        num_contexts=len(context),
        context_sources=[c.metadata["doc_id"] for c in context],
        answer_length=len(answer),
        latency_ms=metrics["latency"],
        retrieval_recall=metrics.get("recall"),
        faithfulness_score=metrics.get("faithfulness"),
    )
```

---

## 7. 持续优化流程

```
周循环：
├── 周一：分析上周用户查询日志
│   └── 识别高频问题和bad case
├── 周二：更新文档/调整分块
├── 周三：改进提示词
├── 周四：A/B测试
└── 周五：发布更新

月循环：
├── 月底：完整评估测试集
├── 对比指标趋势
└── 制定下月优化计划
```
