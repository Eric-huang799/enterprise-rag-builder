# 向量数据库选型指南

## 快速对比表

| 数据库 | 开源 | 托管 | 最大规模 | 最佳适用 |
|--------|------|------|----------|----------|
| **Milvus/Zilliz** | ✅ | ✅ | 百亿级 | 大规模企业 |
| **Pinecone** | ❌ | ✅ | 十亿级 | 快速上线 |
| **Weaviate** | ✅ | ✅ | 亿级 | 多模态/GraphQL |
| **Qdrant** | ✅ | 自托管 | 千万级 | 本地/边缘部署 |
| **Chroma** | ✅ | 嵌入式 | 百万级 | 原型开发 |
| **PGVector** | ✅ | 自托管 | 千万级 | 已有PG环境 |
| **Faiss** | ✅ | 库 | 十亿级 | 研究/自定义 |

---

## 详细对比

### 1. Milvus / Zilliz Cloud

**定位**: 企业级分布式向量数据库

**优势**:
- 十亿级向量支持
- 分布式架构，高可用
- 多种索引类型（IVF、HNSW、DiskANN）
- 混合搜索（向量+标量过滤）
- 丰富的SDK（Python/Java/Go/C++）

**劣势**:
- 部署复杂（需要K8s）
- 资源占用较高

**适用场景**:
- 大型企业知识库
- 推荐系统
- 图像/视频检索

**部署示例**:
```yaml
# docker-compose.yml
version: '3.5'
services:
  etcd:
    image: quay.io/coreos/etcd:v3.5.5
  minio:
    image: minio/minio:RELEASE.2023-03-20T20-16-18Z
  milvus:
    image: milvusdb/milvus:v2.3.3
```

---

### 2. Pinecone

**定位**: 全托管向量数据库服务

**优势**:
- 零运维，即开即用
- 自动扩缩容
- 元数据过滤
- 命名空间隔离
- 混合搜索

**劣势**:
- 闭源
- 按量付费，成本较高
- 数据出境合规问题

**适用场景**:
- 快速原型/MVP
- 不想运维基础设施
- 中小规模应用

**代码示例**:
```python
import pinecone

pinecone.init(api_key="your-api-key", environment="us-west1-gcp")

# 创建索引
pinecone.create_index("my-index", dimension=1536, metric="cosine")

# 连接索引
index = pinecone.Index("my-index")

# 插入向量
index.upsert(vectors=[("id1", [0.1]*1536, {"category": "tech"})])

# 查询
results = index.query(vector=[0.1]*1536, top_k=10, filter={"category": "tech"})
```

---

### 3. Weaviate

**定位**: 开源向量搜索引擎，支持多模态

**优势**:
- GraphQL接口
- 模块化设计（可插拔模型）
- 多模态支持（文本+图像）
- 向量+BM25混合搜索
- 向量+语义搜索

**劣势**:
- 学习曲线较陡
- 社区规模中等

**适用场景**:
- 需要GraphQL接口
- 多模态检索
- 复杂查询场景

**代码示例**:
```python
import weaviate

client = weaviate.Client("http://localhost:8080")

# 创建类（类似表）
schema = {
    "class": "Article",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {"model": "ada", "modelVersion": "002"}
    },
    "properties": [
        {"name": "title", "dataType": ["text"]},
        {"name": "content", "dataType": ["text"]}
    ]
}
client.schema.create_class(schema)

# 查询
result = (
    client.query
    .get("Article", ["title", "content"])
    .with_near_text({"concepts": ["machine learning"]})
    .with_limit(5)
    .do()
)
```

---

### 4. Qdrant

**定位**: 高性能开源向量数据库（Rust实现）

**优势**:
- 高性能（Rust实现）
- 轻量级，易于部署
- 丰富的过滤能力
- 多租户支持
- 混合搜索

**劣势**:
- 生态系统较新
- 超大规模场景待验证

**适用场景**:
- 本地/边缘部署
- 资源受限环境
- 需要高性能

**代码示例**:
```python
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

client = QdrantClient("localhost", port=6333)

# 创建集合
client.create_collection(
    collection_name="my_collection",
    vectors_config=VectorParams(size=768, distance=Distance.COSINE)
)

# 插入
client.upsert(
    collection_name="my_collection",
    points=[
        PointStruct(id=1, vector=[0.1]*768, payload={"category": "tech"})
    ]
)

# 搜索
results = client.search(
    collection_name="my_collection",
    query_vector=[0.1]*768,
    query_filter=Filter(must=[FieldCondition(key="category", match=MatchValue(value="tech"))]),
    limit=10
)
```

---

### 5. Chroma

**定位**: AI原生嵌入式向量数据库

**优势**:
- 零配置，即开即用
- Python原生体验
- 自动Embedding
- 轻量级

**劣势**:
- 不适合大规模生产
- 功能相对简单
- 分布式支持弱

**适用场景**:
- 原型开发
- 本地实验
- 小型应用

**代码示例**:
```python
import chromadb

# 内存模式
client = chromadb.Client()

# 或持久化模式
# client = chromadb.PersistentClient(path="./chroma_db")

# 创建集合
collection = client.create_collection(name="my_collection")

# 添加文档（自动Embedding）
collection.add(
    documents=["This is a document", "This is another document"],
    metadatas=[{"source": "my_source"}, {"source": "my_source"}],
    ids=["id1", "id2"]
)

# 查询
results = collection.query(
    query_texts=["This is a query document"],
    n_results=2
)
```

---

### 6. PGVector

**定位**: PostgreSQL的向量扩展

**优势**:
- 与PostgreSQL一体化
- 支持ACID事务
- 复杂的SQL查询
- 成熟的运维生态

**劣势**:
- 性能不如专用向量库
- 超大规模有限制

**适用场景**:
- 已有PostgreSQL环境
- 需要事务支持
- 结构化+非结构化混合查询

**代码示例**:
```sql
-- 启用扩展
CREATE EXTENSION vector;

-- 创建表
CREATE TABLE items (
    id bigserial PRIMARY KEY,
    embedding vector(1536),
    content text
);

-- 创建索引
CREATE INDEX ON items USING ivfflat (embedding vector_cosine_ops);

-- 插入
INSERT INTO items (embedding, content) VALUES ('[1,2,3]'::vector, 'content');

-- 查询
SELECT * FROM items 
ORDER BY embedding <-> '[1,2,3]'::vector 
LIMIT 5;
```

---

## 选型决策流程

```
是否有现成PostgreSQL?
├── 是 → PGVector (简化架构)
└── 否 → 继续

数据规模?
├── < 100万 → Chroma (快速开始) / Qdrant (生产)
├── 100万-1亿 → Qdrant / Weaviate
└── > 1亿 → Milvus / Pinecone

是否需要托管服务?
├── 是 → Pinecone / Zilliz Cloud
└── 否 → 继续

是否多模态?
├── 是 → Weaviate
└── 否 → Qdrant / Milvus

延迟要求?
├── < 10ms → Qdrant / Milvus (内存索引)
└── < 100ms → 均可
```

---

## 性能基准参考

| 数据库 | 10万向量 | 100万向量 | 1000万向量 |
|--------|----------|-----------|------------|
| Chroma | 50ms | 500ms | 不适用 |
| Qdrant | 5ms | 15ms | 50ms |
| Weaviate | 10ms | 30ms | 100ms |
| Milvus | 5ms | 10ms | 30ms |
| Pinecone | 10ms | 15ms | 20ms |

*注：实际性能取决于硬件配置和索引类型*
