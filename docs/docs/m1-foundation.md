# M1 – Foundation

The foundation module provides the core AI infrastructure: the chat interface, LLM runtime, and vector database.

## Services

### OpenWebUI
The primary user interface. Provides chat, knowledge base management, document upload, and RAG configuration.

- Port: `3000`
- Image: `ghcr.io/open-webui/open-webui:main`
- Connects to Ollama for LLM inference and Postgres for vector storage

### Ollama
Runs local LLMs. Currently serving `gpt-oss:20b`.

- Port: `11434`
- `OLLAMA_KEEP_ALIVE=-1` ensures models stay loaded in VRAM

### Postgres + pgvector
Single database for all persistent data: OpenWebUI metadata, chat history, knowledge bases, and vector embeddings.

- Port: `5432`
- Image: `pgvector/pgvector:pg18`
- Vector column: `vector(1536)` — matches OpenWebUI's default

## Configuration

Key environment variables in `.env`:

```env
POSTGRES_USER=rag
POSTGRES_DB=rag
POSTGRES_PASSWORD=changeme
STACK_HOST=192.168.2.230
```

Key OpenWebUI environment variables in `m1-foundation/docker-compose.yaml`:

```yaml
VECTOR_DB: pgvector
RAG_EMBEDDING_ENGINE: openai
RAG_EMBEDDING_MODEL: BAAI/bge-m3
RAG_OPENAI_API_BASE_URL: http://embedding:8000/v1
CONTENT_EXTRACTION_ENGINE: docling
DOCLING_SERVER_URL: http://docling:5001
OLLAMA_BASE_URL: http://litellm:4000
```

!!! note "Why OLLAMA_BASE_URL points to LiteLLM"
    OpenWebUI routes all LLM calls through LiteLLM so that Phoenix can trace them. LiteLLM then forwards to Ollama.

## Adding a New Model

```bash
docker exec rag-system-ollama-1 ollama pull <model-name>
```

Then configure it in OpenWebUI under Settings → Models.
