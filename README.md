# DGX Spark – AI Stack

A fully local AI infrastructure stack built for the NVIDIA DGX Spark (GB10). Runs entirely on-premise — no cloud APIs, no data leaving your machine.

> **This is a development and evaluation stack.** It is designed for prototyping, learning, and experimentation — not for production use. Use it as inspiration and reference for building your own systems.

## What's included

| Module | Services | Purpose |
|--------|----------|---------|
| M1 Foundation | OpenWebUI, Ollama, Postgres/pgvector | Chat interface, LLM inference, vector storage |
| M2 Ingestion | Docling, BGE-M3 via vLLM | GPU document parsing, embeddings |
| M3 Observability | Prometheus, Grafana, Phoenix, LiteLLM | Metrics, GPU monitoring, LLM tracing |
| M4 Evals | FastAPI + RAGAS | RAG quality evaluation |
| M5 Tools | Homepage, Ollama Watchdog | Landing page, infrastructure utilities |

## Quick Start

**Prerequisites:** Docker with NVIDIA Container Toolkit, NVIDIA DGX Spark or compatible ARM64 GPU machine.

```bash
# 1. Clone
git clone <repo-url>
cd rag-system

# 2. Configure
cp .env.example .env
# Edit .env — set STACK_HOST to your machine's IP address

# 3. Start
docker compose up -d
```

Open **Homepage** at `http://<STACK_HOST>:8888` to access all services.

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
| Embedding (BGE-M3) | 8001 | Embedding API |

## Configuration

Copy `.env.example` to `.env` and set:

```env
POSTGRES_USER=rag
POSTGRES_DB=rag
POSTGRES_PASSWORD=changeme

GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=changeme

LITELLM_MASTER_KEY=sk-rag-system

STACK_HOST=192.168.2.230   # your machine's IP
```

## Documentation

Full documentation is available at `http://<STACK_HOST>:8000` after starting the stack.

Covers:
- Architecture and design decisions
- Module-by-module breakdown
- How to add documents
- How to improve RAG quality
- How to add agents

## Adding Documents

1. Open OpenWebUI at `http://<STACK_HOST>:3000`
2. Go to **Workspace → Knowledge → + New Knowledge Base**
3. Upload PDFs, DOCX, or other supported formats
4. Use the knowledge base in chat via the **+** button

## Evaluating RAG Quality

Open the Eval Service at `http://<STACK_HOST>:8080`, select a collection, and click **Run Eval**. Results show:

- **Faithfulness** — is the answer grounded in the retrieved context?
- **Answer Relevancy** — does the answer address the question?

## Project Structure

```
rag-system/
├── docker-compose.yaml       # Root compose — includes all modules
├── .env                      # Local config (not committed)
├── .env.example              # Template
├── m1-foundation/            # OpenWebUI, Ollama, Postgres
├── m2-ingestion/             # Docling, BGE-M3
├── m3-observability/         # Prometheus, Grafana, Phoenix, LiteLLM
├── m4-evals/                 # FastAPI eval service
├── m5-tools/                 # Homepage, watchdog
└── docs/                     # MkDocs documentation
```

## Hardware

Built and tested on NVIDIA DGX Spark (GB10, 128GB unified memory, ARM64). Should work on any NVIDIA GPU machine with Docker and sufficient VRAM.

Minimum recommended: 24GB VRAM for running a 20B parameter model alongside embeddings and document parsing.
