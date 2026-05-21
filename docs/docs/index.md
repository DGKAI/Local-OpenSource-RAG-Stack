# DGX Spark – AI Stack

!!! warning "Development & Evaluation Stack"
    This is **not** a production-ready system. It is designed for local experimentation, prototyping, and learning. Use it as inspiration and reference — not as a blueprint to copy directly into production.

A fully local AI infrastructure stack built for the NVIDIA DGX Spark (GB10). Designed for RAG workloads, LLM inference, document ingestion, observability, and evaluation — all running on a single machine with no cloud dependencies.

## What this is

This stack gives you a complete local AI platform:

- **Chat interface** with knowledge base support (OpenWebUI)
- **GPU-accelerated document parsing** (Docling)
- **Semantic search** via vector embeddings (BGE-M3)
- **LLM inference** via Ollama with LiteLLM proxy
- **Full observability** — LLM traces, GPU metrics, system metrics
- **Automated RAG evaluation** with RAGAS scores

## Quick Start

```bash
# 1. Clone the repo
git clone <repo-url>
cd rag-system

# 2. Configure your environment
cp .env.example .env
# Edit .env: set STACK_HOST to your machine's IP

# 3. Start the stack
docker compose up -d
```

That's it. All services start automatically. Open Homepage at `http://<STACK_HOST>:8888` to access all services.

## Services

| Service | Port | Description |
|---------|------|-------------|
| OpenWebUI | 3000 | Chat interface & knowledge base |
| Homepage | 8888 | Service landing page |
| Grafana | 3001 | System & GPU monitoring |
| Phoenix | 6006 | LLM tracing |
| Eval Service | 8080 | RAG evaluation |
| Docling | 5001 | Document parser UI |
| Prometheus | 9090 | Metrics |
| LiteLLM | 4000 | LLM proxy |

## Prerequisites

- NVIDIA DGX Spark or compatible ARM64 GPU machine
- Docker with NVIDIA Container Toolkit
- 128GB+ unified memory recommended
