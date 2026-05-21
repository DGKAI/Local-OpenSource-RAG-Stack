# Adding Documents

## Via OpenWebUI (Recommended)

1. Open OpenWebUI at `http://<STACK_HOST>:3000`
2. Go to **Workspace → Knowledge**
3. Click **+ New Knowledge Base**
4. Give it a name and upload your documents
5. Wait for processing — large PDFs may take 1–2 minutes

The document goes through the full ingestion pipeline: Docling parses it, BGE-M3 embeds the chunks, and everything lands in Postgres.

## Using the Knowledge Base in Chat

1. Start a new chat
2. Click the **+** icon next to the message input
3. Select your knowledge base
4. Ask questions — the system retrieves relevant chunks and uses them as context

## Supported File Types

- PDF (including scanned — Docling uses OCR)
- DOCX, PPTX, XLSX
- Markdown, HTML, TXT

## Troubleshooting

**Upload times out**

Increase `DOCLING_SERVE_MAX_SYNC_WAIT` in `m2-ingestion/docker-compose.yaml` and `RAG_TIMEOUT` in `m1-foundation/docker-compose.yaml`.

**Document uploads but chat doesn't use it**

Make sure you selected the knowledge base in the chat session. The knowledge base selector appears when you click **+** next to the input.

**OCR results are poor**

Docling's OCR works best on clearly scanned documents. For native PDFs with embedded text, OCR is bypassed automatically.
