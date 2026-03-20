# Enterprise RAG Builder

[![OpenClaw Skill](https://img.shields.io/badge/OpenClaw-Skill-blue)](https://github.com/openclaw/openclaw)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> 🏗️ **用自然语言描述，自动生成企业级RAG系统**

这是一个 [OpenClaw](https://github.com/openclaw/openclaw) Skill，让你只需描述需求，就能秒级生成生产级RAG（检索增强生成）系统的完整代码框架。

---

## ✨ 特性

- 📝 **自然语言驱动** - 描述你的需求，自动生成架构方案
- 🏗️ **多种架构模式** - Naive RAG / Advanced RAG / Modular RAG
- 🗄️ **向量数据库选型** - Qdrant / Milvus / Chroma / Pinecone 等
- 📊 **完整评估体系** - 检索质量 + 生成质量指标
- 🐳 **一键部署** - Docker Compose 快速启动
- 🔧 **模块化设计** - 各组件可独立替换

---

## 🚀 使用方式

### 安装

```bash
# 复制到 OpenClaw skills 目录
cp enterprise-rag-builder.skill ~/.openclaw/skills/
```

### 对话使用

安装后，只需对OpenClaw说：

> *"帮我搭建一个客服知识库RAG系统，处理10万条FAQ"*

> *"需要一个支持混合检索的企业文档问答系统"*

> *"做一个医疗领域的RAG，要求高精度检索"*

Agent 会自动：
1. 分析你的需求场景
2. 推荐合适的架构模式
3. 选择最优技术栈
4. 生成完整项目代码

---

## 📁 生成的项目结构

```
my-rag-project/
├── src/
│   ├── ingestion/          # 文档处理
│   │   ├── loaders/        # PDF/Word/Markdown加载器
│   │   ├── chunkers/       # 语义分块策略
│   │   └── embeddings/     # 向量化服务
│   ├── retrieval/          # 检索模块
│   │   ├── vector_store.py # 向量数据库接口
│   │   ├── search.py       # 检索逻辑
│   │   └── reranker.py     # 重排序
│   ├── generation/         # 生成模块
│   │   ├── llm_client.py   # LLM接口
│   │   └── prompt_templates/
│   └── evaluation/         # 评估模块
│       └── evaluator.py    # RAG评估器
├── scripts/
│   ├── ingest.py           # 文档导入
│   ├── search.py           # 检索查询
│   └── evaluate.py         # 系统评估
├── docker/
│   └── docker-compose.yml  # 一键启动
├── config/
│   └── rag_config.yaml     # 系统配置
└── requirements.txt
```

---

## 📚 参考资料

本Skill包含以下详细文档：

| 文档 | 内容 |
|------|------|
| [rag-patterns.md](references/rag-patterns.md) | RAG架构模式详解 |
| [vectordb-guide.md](references/vectordb-guide.md) | 向量数据库选型指南 |
| [evaluation-metrics.md](references/evaluation-metrics.md) | 评估指标体系 |
| [best-practices.md](references/best-practices.md) | 生产环境最佳实践 |

---

## 🛠️ 技术栈

- **向量数据库**: Qdrant / Milvus / Chroma / Pinecone
- **Embedding**: BGE / OpenAI / Cohere
- **LLM**: GPT-4 / Claude / 本地模型
- **框架**: Python + OpenClaw Skills

---

## 📝 示例

### 示例1：电商客服RAG

**输入描述**:
> "电商客服RAG，处理退货退款政策、物流查询、商品咨询，10万条FAQ，响应<500ms"

**输出方案**:
- 架构: Advanced RAG + 查询路由
- 向量库: Qdrant
- Embedding: bge-large-zh
- 检索: 混合检索 + 重排序

### 示例2：企业文档知识库

**输入描述**:
> "技术文档检索，PDF论文、Markdown、Confluence，支持代码片段，50万页"

**输出方案**:
- 架构: Modular RAG + 多路召回
- 向量库: Milvus（分布式）
- Embedding: text-embedding-3-large
- 分块: 层次化分块

---

## 🤝 贡献

欢迎提交Issue和PR！

---

## 📄 License

MIT License - 详见 [LICENSE](LICENSE)

---

<p align="center">
  Built with ❤️ for <a href="https://github.com/openclaw/openclaw">OpenClaw</a>
</p>
