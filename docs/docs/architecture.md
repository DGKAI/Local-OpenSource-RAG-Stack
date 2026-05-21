# Architecture

!!! warning "This is a development and evaluation stack"
    This stack is designed for local experimentation, prototyping, and learning. It is **not** a production-ready system. Design decisions prioritize simplicity and ease of deployment over scalability, resilience, and security. Before building a production system, rethink the architecture for your specific requirements — database schema, backup strategy, authentication, network isolation, and scaling all need proper consideration.

## Design Philosophy

This stack is built around three principles:

1. **Everything local** — no cloud APIs, no external dependencies, full data sovereignty
2. **Modular** — each module can be started, stopped, or replaced independently
3. **Observable** — every LLM call is traced, every GPU metric is recorded

## Module Overview

```
M1 Foundation    → OpenWebUI, Ollama, Postgres/pgvector
M2 Ingestion     → Docling (GPU PDF parse), BGE-M3 (embeddings)
M3 Observability → Prometheus, Grafana, Phoenix, LiteLLM
M4 Evals         → FastAPI + RAGAS + Postgres job store
M5 Tools         → Homepage landing page + Ollama watchdog
```

## Data Flow

### Document Ingestion
```
PDF Upload → OpenWebUI → Docling (GPU) → Chunks → BGE-M3 → Postgres pgvector
```

### RAG Query
```
Question → BGE-M3 (embed) → pgvector search → Top-K chunks → LiteLLM → Ollama → Answer
```

### LLM Tracing
```
Every LLM call → LiteLLM proxy → Phoenix traces
```

## Key Design Decisions

### Why Ollama for LLM, vLLM for Embeddings?
vLLM downloads models directly from HuggingFace. Without a HuggingFace token, downloads are rate-limited — tolerable for small embedding models like BGE-M3 (~1.5GB) but painful for large LLMs (13B+ parameters). Ollama has its own model registry with no token required, making it the pragmatic choice for the LLM. If you want to run a HuggingFace LLM via vLLM, set `HF_TOKEN` in your `.env` and swap out the Ollama service.

### Why LiteLLM as proxy?
LiteLLM sits between OpenWebUI and Ollama to enable Phoenix tracing. It also provides a unified API for future model swaps.

### Why Postgres for everything?
For this dev stack, Postgres with pgvector handles both relational data and vector similarity search in a single service — simple to run locally.

In a production system you would likely want to separate concerns: a dedicated vector database (Qdrant, Weaviate, Milvus), a separate application database, proper backup and replication strategies, and a schema designed for your specific data model. The OpenWebUI schema used here is owned by that project and may change between versions.

### Why RAGAS for evaluation?
RAGAS provides reference-free metrics that work without pre-labeled ground truth — suitable for quick iteration in a dev environment. Production evaluation systems typically require human-labeled datasets, domain-specific metrics, and more rigorous test set construction.

## What This Stack Is Good For

- Learning how RAG systems work end-to-end
- Prototyping document Q&A applications
- Evaluating LLMs and embedding models on your own data
- Testing observability and monitoring setups
- Inspiration and reference for building production systems

## What You Need to Rethink for Production

- **Database** — schema design, migrations, backups, replication
- **Authentication** — OpenWebUI's auth is basic; production needs proper IAM
- **Network** — no TLS, no network isolation, all ports exposed
- **Scaling** — single machine, no horizontal scaling
- **Model serving** — Ollama is not optimized for high concurrency
- **Data pipelines** — ingestion here is manual; production needs automated pipelines
