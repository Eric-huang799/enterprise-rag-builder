#!/usr/bin/env python3
"""Enterprise RAG Project Generator"""
import argparse
import yaml
from pathlib import Path
from datetime import datetime

class RAGProjectGenerator:
    def __init__(self, config_path, output_dir):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        self.output_dir = Path(output_dir)
        self.project_name = self.config["project"]["name"]
        self.project_path = self.output_dir / self.project_name
        
    def generate(self):
        print(f"Generating RAG project: {self.project_name}")
        self.create_dirs()
        self.gen_ingestion()
        self.gen_retrieval()
        self.gen_generation()
        self.gen_scripts()
        self.gen_config()
        self.gen_docker()
        self.gen_requirements()
        self.gen_readme()
        print(f"Done: {self.project_path}")
        
    def create_dirs(self):
        for d in ["src/ingestion", "src/retrieval", "src/generation", "src/evaluation", "scripts", "docker", "config"]:
            (self.project_path / d).mkdir(parents=True, exist_ok=True)
            
    def gen_ingestion(self):
        code = '''class SemanticChunker:
    def __init__(self, chunk_size=512, overlap=50):
        self.chunk_size = chunk_size
        self.overlap = overlap
    def chunk(self, doc):
        paragraphs = doc["content"].split('\\n\\n')
        chunks, current, cid = [], "", 0
        for p in paragraphs:
            if len(current) + len(p) < self.chunk_size:
                current += p + "\\n\\n"
            else:
                if current:
                    chunks.append({"content": current.strip(), "metadata": {**doc["metadata"], "chunk_id": cid}})
                    cid += 1
                current = p + "\\n\\n"
        if current:
            chunks.append({"content": current.strip(), "metadata": {**doc["metadata"], "chunk_id": cid}})
        return chunks
'''
        self.write("src/ingestion/chunker.py", code)
        
        emb = '''from sentence_transformers import SentenceTransformer
class EmbeddingService:
    def __init__(self, model="BAAI/bge-large-zh"):
        self.model = SentenceTransformer(model)
    def embed(self, texts):
        return self.model.encode(texts, convert_to_numpy=True).tolist()
    def embed_query(self, text):
        return self.embed([text])[0]
'''
        self.write("src/ingestion/embedding.py", emb)
        
    def gen_retrieval(self):
        vs = '''from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
class VectorStore:
    def __init__(self, host="localhost", port=6333, collection="rag", dim=1024):
        self.client = QdrantClient(host, port)
        self.collection = collection
        if collection not in [c.name for c in self.client.get_collections().collections]:
            self.client.create_collection(collection, vectors_config=VectorParams(size=dim, distance=Distance.COSINE))
    def add(self, docs, embeddings):
        points = [PointStruct(id=i, vector=emb, payload=doc) for i, (doc, emb) in enumerate(zip(docs, embeddings))]
        self.client.upsert(self.collection, points)
    def search(self, query_emb, top_k=10):
        return self.client.search(self.collection, query_emb, limit=top_k)
'''
        self.write("src/retrieval/vector_store.py", vs)
        
    def gen_generation(self):
        llm = '''import openai
class LLMClient:
    def __init__(self, model="gpt-4", api_key=None):
        self.model = model
        self.client = openai.OpenAI(api_key=api_key)
    def generate(self, prompt, context=None):
        msgs = [{"role": "system", "content": "You are a helpful assistant."}]
        if context:
            ctx = "\\n".join([c["content"] for c in context])
            msgs.append({"role": "user", "content": f"Context: {ctx}\\n\\nQuestion: {prompt}"})
        else:
            msgs.append({"role": "user", "content": prompt})
        return self.client.chat.completions.create(model=self.model, messages=msgs).choices[0].message.content
'''
        self.write("src/generation/llm.py", llm)
        
        pipe = '''class RAGPipeline:
    def __init__(self, embedder, store, llm):
        self.embedder, self.store, self.llm = embedder, store, llm
    def query(self, question):
        emb = self.embedder.embed_query(question)
        contexts = self.store.search(emb)
        answer = self.llm.generate(question, contexts)
        return {"question": question, "answer": answer, "contexts": contexts}
'''
        self.write("src/pipeline.py", pipe)
        
    def gen_scripts(self):
        ingest = '''#!/usr/bin/env python3
from src.ingestion.chunker import SemanticChunker
from src.ingestion.embedding import EmbeddingService
from src.retrieval.vector_store import VectorStore
loader = DocumentLoader()
chunker = SemanticChunker()
emb = EmbeddingService()
store = VectorStore()
doc = loader.load("data/sample.txt")
chunks = chunker.chunk(doc)
store.add(chunks, emb.embed([c["content"] for c in chunks]))
'''
        self.write("scripts/ingest.py", ingest)
        
        search = '''#!/usr/bin/env python3
from src.pipeline import RAGPipeline
from src.ingestion.embedding import EmbeddingService
from src.retrieval.vector_store import VectorStore
from src.generation.llm import LLMClient
rag = RAGPipeline(EmbeddingService(), VectorStore(), LLMClient())
print(rag.query("Your question here"))
'''
        self.write("scripts/search.py", search)
        
    def gen_config(self):
        cfg = '''project:
  name: my-rag-project
vector_store:
  provider: qdrant
  host: localhost
  port: 6333
embedding:
  model: BAAI/bge-large-zh
retrieval:
  top_k: 5
'''
        self.write("config/config.yaml", cfg)
        
    def gen_docker(self):
        dc = '''version: '3.8'
services:
  qdrant:
    image: qdrant/qdrant:latest
    ports: ["6333:6333"]
    volumes: ["qdrant_storage:/qdrant/storage"]
volumes:
  qdrant_storage:
'''
        self.write("docker/docker-compose.yml", dc)
        
    def gen_requirements(self):
        req = '''qdrant-client>=1.6.0
sentence-transformers>=2.2.0
openai>=1.0.0
pyyaml>=6.0
'''
        self.write("requirements.txt", req)
        
    def gen_readme(self):
        rd = f'''# {self.project_name}
Enterprise RAG System

## Quick Start
```bash
pip install -r requirements.txt
cd docker && docker-compose up -d
python scripts/ingest.py
python scripts/search.py
```
'''
        self.write("README.md", rd)
        
    def write(self, rel_path, content):
        fp = self.project_path / rel_path
        fp.parent.mkdir(parents=True, exist_ok=True)
        with open(fp, 'w', encoding='utf-8') as f:
            f.write(content)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", "-c", required=True)
    p.add_argument("--output", "-o", default="./")
    args = p.parse_args()
    RAGProjectGenerator(args.config, args.output).generate()

if __name__ == "__main__":
    main()
'''
        self.write_file("C:/Users/lenovo/.openclaw/workspace/skills/enterprise-rag-builder/scripts/generate_rag_project.py", content)
