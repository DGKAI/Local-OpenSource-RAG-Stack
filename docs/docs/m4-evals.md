# M4 – Evals

The evaluation module measures RAG quality using RAGAS metrics. It runs as a persistent FastAPI service with a web UI.

## Service

- Port: `8080`
- Job persistence: Postgres `eval_jobs` table — survives container restarts

## How It Works

### Step 1: Test Set Generation
The eval service reads chunks from a collection in Postgres and asks the LLM to generate one question per chunk. These questions serve as a synthetic test set — no manual labeling required.

### Step 2: RAG Pipeline
For each generated question, the service:
1. Embeds the question using BGE-M3
2. Retrieves the top-3 most similar chunks from Postgres
3. Asks the LLM to answer based on the retrieved context

### Step 3: RAGAS Scoring
RAGAS evaluates each question-answer-context triplet and produces two scores:

| Metric | What it measures | Good score |
|--------|-----------------|------------|
| **Faithfulness** | Are all claims in the answer supported by the retrieved context? | > 0.8 |
| **Answer Relevancy** | Does the answer actually address the question? | > 0.8 |

## Running an Evaluation

1. Open `http://<STACK_HOST>:8080`
2. Upload at least one document to OpenWebUI first
3. Click **▶ Run Eval** next to a collection
4. Wait 2–5 minutes for the job to complete
5. Scores appear automatically

## Improving Your Scores

### Faithfulness is low (< 0.7)

The LLM is adding information not present in the context (hallucinating).

- Make the system prompt stricter: add "Answer ONLY based on the provided context. If the answer is not in the context, say so."
- Reduce chunk size so retrieved context is more focused
- Increase the number of retrieved chunks (top-K) from 3 to 5–7

### Answer Relevancy is low (< 0.7)

The retrieval is not finding the right chunks, or the LLM is giving generic answers.

- Improve document quality — remove headers, footers, and noise before uploading
- Try a different chunking strategy in OpenWebUI settings
- Consider adding a reranker between retrieval and generation

## Job History

All eval jobs are stored in Postgres and persist across restarts:

```sql
SELECT id, collection, status, scores, created_at 
FROM eval_jobs 
ORDER BY created_at DESC;
```
