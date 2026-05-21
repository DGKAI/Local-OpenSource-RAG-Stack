import asyncpg
import httpx
import json
import os
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from datasets import Dataset

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_USER = os.getenv("POSTGRES_USER", "rag")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")
POSTGRES_DB = os.getenv("POSTGRES_DB", "rag")
EMBEDDING_URL = os.getenv("EMBEDDING_URL", "http://embedding:8000/v1")
LLM_URL = os.getenv("LLM_URL", "http://litellm:4000/v1")
LLM_API_KEY = os.getenv("LLM_API_KEY", "sk-rag-system")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-oss:20b")


async def get_collections():
    conn = await asyncpg.connect(
        host=POSTGRES_HOST, user=POSTGRES_USER,
        password=POSTGRES_PASSWORD, database=POSTGRES_DB
    )
    try:
        rows = await conn.fetch("""
            SELECT 
                dc.collection_name,
                COUNT(*) as chunk_count,
                COALESCE(k.name, dc.collection_name) as display_name
            FROM document_chunk dc
            LEFT JOIN knowledge k ON k.id = dc.collection_name
            GROUP BY dc.collection_name, k.name
            ORDER BY dc.collection_name
        """)
        return [{"collection_name": r["collection_name"], "chunk_count": r["chunk_count"], "display_name": r["display_name"]} for r in rows]
    except Exception:
        return []
    finally:
        await conn.close()


async def get_chunks(collection_name: str, limit: int = 30):
    conn = await asyncpg.connect(
        host=POSTGRES_HOST, user=POSTGRES_USER,
        password=POSTGRES_PASSWORD, database=POSTGRES_DB
    )
    try:
        rows = await conn.fetch("""
            SELECT text FROM document_chunk
            WHERE collection_name = $1
            LIMIT $2
        """, collection_name, limit)
        return [r["text"] for r in rows]
    finally:
        await conn.close()


def get_llm():
    return ChatOpenAI(
        model=LLM_MODEL, base_url=LLM_URL,
        api_key=LLM_API_KEY, temperature=0
    )


def get_embeddings():
    return OpenAIEmbeddings(
        model="BAAI/bge-m3", base_url=EMBEDDING_URL, api_key="dummy"
    )


async def query_rag(question: str, collection_name: str):
    async with httpx.AsyncClient(timeout=60) as client:
        emb_response = await client.post(
            f"{EMBEDDING_URL}/embeddings",
            json={"model": "BAAI/bge-m3", "input": question},
            headers={"Authorization": "Bearer dummy"}
        )
        question_embedding = emb_response.json()["data"][0]["embedding"]
        if len(question_embedding) < 1536:
            question_embedding = question_embedding + [0.0] * (1536 - len(question_embedding))

        conn = await asyncpg.connect(
            host=POSTGRES_HOST, user=POSTGRES_USER,
            password=POSTGRES_PASSWORD, database=POSTGRES_DB
        )
        rows = await conn.fetch("""
            SELECT text FROM document_chunk
            WHERE collection_name = $1
            ORDER BY vector <=> $2::vector
            LIMIT 3
        """, collection_name, str(question_embedding))
        await conn.close()

        contexts = [r["text"] for r in rows]
        context_str = "\n\n".join(contexts)

        llm_response = await client.post(
            f"{LLM_URL}/chat/completions",
            json={
                "model": LLM_MODEL,
                "messages": [
                    {"role": "system", "content": f"Answer based on this context:\n{context_str}"},
                    {"role": "user", "content": question}
                ]
            },
            headers={"Authorization": f"Bearer {LLM_API_KEY}"}
        )
        answer = llm_response.json()["choices"][0]["message"]["content"]
        return answer, contexts


async def run_eval(collection_name: str, job_id: str, job_store: dict, save_callback=None):
    async def update(data):
        job_store[job_id] = data
        if save_callback:
            await save_callback(data)

    try:
        await update({"status": "generating_testset", "collection": collection_name})

        chunks = await get_chunks(collection_name, limit=30)
        if not chunks:
            await update({"status": "failed", "collection": collection_name, "error": "No chunks found"})
            return

        llm = get_llm()
        questions = []
        for chunk in chunks[:5]:
            response = llm.invoke(
                f"Generate one specific question that can be answered using this text. Return only the question:\n\n{chunk}"
            )
            questions.append(response.content.strip())

        await update({
            "status": "running_eval",
            "collection": collection_name,
            "progress": f"Generated {len(questions)} test questions"
        })

        eval_data = {"question": [], "answer": [], "contexts": []}
        for question in questions:
            answer, contexts = await query_rag(question, collection_name)
            eval_data["question"].append(question)
            eval_data["answer"].append(answer)
            eval_data["contexts"].append(contexts)

        dataset = Dataset.from_dict(eval_data)
        llm_wrapper = LangchainLLMWrapper(llm)
        emb_wrapper = LangchainEmbeddingsWrapper(get_embeddings())

        result = evaluate(
            dataset=dataset,
            metrics=[faithfulness, answer_relevancy],
            llm=llm_wrapper,
            embeddings=emb_wrapper
        )

        scores = result.to_pandas()[["faithfulness", "answer_relevancy"]].mean().to_dict()

        await update({
            "status": "completed",
            "collection": collection_name,
            "scores": {k: round(float(v), 3) for k, v in scores.items()},
            "questions": questions
        })

    except Exception as e:
        await update({
            "status": "failed",
            "collection": collection_name,
            "error": str(e)
        })
