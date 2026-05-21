# M2 – Ingestion

The ingestion module handles document parsing and embedding generation.

## Services

### Docling
GPU-accelerated document parser. Converts PDFs, Word documents, and other formats into clean Markdown that OpenWebUI can chunk and embed.

- Port: `5001`
- Image: `ghcr.io/docling-project/docling-serve-cu130:main` (CUDA 13.0, ARM64)
- UI available at `http://<STACK_HOST>:5001/ui`

Docling uses GPU for layout analysis and OCR. During document processing you will see a GPU utilization spike in Grafana.

### BGE-M3 Embedding Service
OpenAI-compatible embedding API serving `BAAI/bge-m3` via vLLM.

- Port: `8001`
- Model: `BAAI/bge-m3` — multilingual, strong retrieval performance
- Output: 1024-dimensional vectors, zero-padded to 1536 to match OpenWebUI's pgvector schema

## How Document Ingestion Works

1. User uploads a PDF in OpenWebUI
2. OpenWebUI sends the file to Docling at `http://docling:5001`
3. Docling parses the document using GPU-accelerated layout models
4. The parsed Markdown is returned to OpenWebUI
5. OpenWebUI chunks the text and sends each chunk to BGE-M3 for embedding
6. The chunks and their vectors are stored in Postgres `document_chunk` table

## Configuration

```yaml
DOCLING_SERVE_MAX_SYNC_WAIT: 600  # timeout for large documents
DOCLING_DEVICE: cuda
```

!!! warning "Large Documents"
    Documents over 50MB may exceed the timeout. Increase `DOCLING_SERVE_MAX_SYNC_WAIT` if needed.

## Supported Formats

Docling supports: PDF, DOCX, PPTX, XLSX, HTML, Markdown, and more.
