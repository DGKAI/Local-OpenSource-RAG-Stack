# Improving RAG Quality

After running an evaluation, use the scores to guide improvements.

## Understanding Your Scores

Run an eval first (`http://<STACK_HOST>:8080`), then come back here.

### Faithfulness: measures hallucination

A score of **0.7** means 30% of claims in answers are not backed by the retrieved context. The LLM is making things up.

A score of **> 0.85** is good. Above **0.9** is excellent.

### Answer Relevancy: measures retrieval quality

A score of **0.764** means roughly 24% of answers miss the point of the question. Either the wrong chunks are retrieved or the LLM ignores them.

A score of **> 0.8** is good.

## Improving Faithfulness

### 1. Stricter System Prompt

In OpenWebUI → Settings → System Prompt, add:

```
Answer ONLY based on the information provided in the context below. 
If the answer cannot be found in the context, respond with: 
"I don't have enough information in the provided documents to answer this."
Do not use prior knowledge.
```

### 2. Smaller Chunks

Smaller chunks = more focused context = less room for hallucination. In OpenWebUI → Settings → RAG:

- Chunk size: try 500 tokens (default is usually 1000)
- Chunk overlap: 50–100 tokens

### 3. More Context (Higher Top-K)

Retrieve more chunks so the LLM has better coverage. In OpenWebUI → Settings → RAG:

- Top K: increase from 3 to 5 or 7

## Improving Answer Relevancy

### 1. Document Quality

Clean documents produce better embeddings. Before uploading:

- Remove headers, footers, page numbers
- Remove tables of contents if they're noise
- Split very large documents into focused topic areas

### 2. Better Chunking Strategy

In OpenWebUI → Settings → RAG, try:

- **Semantic chunking** instead of fixed-size chunking (if available)
- Smaller chunk size with more overlap

### 3. Query Rewriting

Some models respond better when the query is rewritten before retrieval. This is a more advanced technique that requires custom tooling.

## Iterative Improvement Loop

```
Upload documents
    ↓
Run eval → note scores
    ↓
Make one change (system prompt, chunk size, top-K)
    ↓
Run eval again
    ↓
Compare scores
    ↓
Keep the change if scores improved
```

Small, isolated changes make it easier to understand what actually helps.
