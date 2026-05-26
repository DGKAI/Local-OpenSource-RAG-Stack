import uuid
import json
from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import HTMLResponse
from eval import get_collections, run_eval
import asyncpg
import os

app = FastAPI(title="RAG Eval Service")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_USER = os.getenv("POSTGRES_USER", "rag")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")
POSTGRES_DB = os.getenv("POSTGRES_DB", "rag")


async def get_db():
    return await asyncpg.connect(
        host=POSTGRES_HOST, user=POSTGRES_USER,
        password=POSTGRES_PASSWORD, database=POSTGRES_DB
    )


async def init_db():
    import asyncio
    for i in range(10):
        try:
            conn = await get_db()
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS eval_jobs (
                    id TEXT PRIMARY KEY,
                    collection TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'queued',
                    progress TEXT,
                    scores JSONB,
                    error TEXT,
                    questions JSONB,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.close()
            print("Database initialized successfully")
            return
        except Exception as e:
            print(f"Waiting for Postgres... ({i+1}/10): {e}")
            await asyncio.sleep(5)
    raise Exception("Postgres not available after 10 retries")


async def save_job(job_id: str, data: dict):
    conn = await get_db()
    await conn.execute("""
        INSERT INTO eval_jobs (id, collection, status, progress, scores, error, questions, updated_at)
        VALUES ($1, $2, $3, $4, $5, $6, $7, NOW())
        ON CONFLICT (id) DO UPDATE SET
            status = EXCLUDED.status,
            progress = EXCLUDED.progress,
            scores = EXCLUDED.scores,
            error = EXCLUDED.error,
            questions = EXCLUDED.questions,
            updated_at = NOW()
    """,
        job_id,
        data.get("collection"),
        data.get("status", "queued"),
        data.get("progress"),
        json.dumps(data["scores"]) if data.get("scores") else None,
        data.get("error"),
        json.dumps(data["questions"]) if data.get("questions") else None
    )
    await conn.close()


async def load_job(job_id: str):
    conn = await get_db()
    row = await conn.fetchrow("SELECT * FROM eval_jobs WHERE id = $1", job_id)
    await conn.close()
    if not row:
        return None
    return {
        "status": row["status"],
        "collection": row["collection"],
        "progress": row["progress"],
        "scores": json.loads(row["scores"]) if row["scores"] else None,
        "error": row["error"],
        "questions": json.loads(row["questions"]) if row["questions"] else None,
        "created_at": str(row["created_at"]),
        "updated_at": str(row["updated_at"])
    }


async def load_all_jobs():
    conn = await get_db()
    rows = await conn.fetch("SELECT * FROM eval_jobs ORDER BY created_at DESC LIMIT 50")
    await conn.close()
    result = {}
    for row in rows:
        result[row["id"]] = {
            "status": row["status"],
            "collection": row["collection"],
            "progress": row["progress"],
            "scores": json.loads(row["scores"]) if row["scores"] else None,
            "error": row["error"],
            "created_at": str(row["created_at"]),
            "updated_at": str(row["updated_at"])
        }
    return result


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/", response_class=HTMLResponse)
async def index():
    collections = await get_collections()
    all_jobs = await load_all_jobs()

    collection_rows = ""
    for c in collections:
        collection_rows += f"""
        <tr>
            <td>{c['collection_name']}</td>
            <td>{c['chunk_count']} chunks</td>
            <td><button onclick="runEval('{c['collection_name']}')" class="btn">▶ Run Eval</button></td>
        </tr>"""

    existing_jobs = ""
    for job_id, job in all_jobs.items():
        scores_html = ""
        if job.get("scores"):
            for k, v in job["scores"].items():
                scores_html += f'<span class="score">{k}: <span class="score-value">{v}</span></span>'
        existing_jobs += f"""
        <div class="job job-{job['status']}" id="job-{job_id}">
            <strong>{job['collection']}</strong>
            <span style="color:#666; font-size:0.8rem; margin-left:10px">{job_id[:8]}</span>
            <br><small style="color:#888">Status: {job['status']} {('– ' + job['progress']) if job.get('progress') else ''}</small>
            {('<br><br>' + scores_html) if scores_html else ''}
            {('<br><small style="color:#cc3300">' + job['error'] + '</small>') if job.get('error') else ''}
            <br><small style="color:#444">{job['created_at']}</small>
        </div>"""

    return f"""<!DOCTYPE html>
    <html><head><title>RAG Eval Service</title>
    <style>
        body {{ font-family: -apple-system, sans-serif; max-width: 900px; margin: 40px auto; padding: 0 20px; background: #0f0f0f; color: #e0e0e0; }}
        h1 {{ color: #76b900; }}
        h2 {{ color: #aaa; font-size: 1rem; text-transform: uppercase; letter-spacing: 2px; margin-top: 40px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
        th {{ text-align: left; padding: 10px; background: #1a1a1a; color: #76b900; }}
        td {{ padding: 10px; border-bottom: 1px solid #222; }}
        .btn {{ background: #76b900; color: #000; border: none; padding: 6px 14px; border-radius: 4px; cursor: pointer; font-weight: bold; }}
        .btn:hover {{ background: #8fd000; }}
        .job {{ background: #1a1a1a; border-radius: 8px; padding: 16px; margin-bottom: 12px; }}
        .job-queued {{ border-left: 3px solid #666; }}
        .job-generating_testset {{ border-left: 3px solid #f0a500; }}
        .job-running_eval {{ border-left: 3px solid #0af; }}
        .job-completed {{ border-left: 3px solid #76b900; }}
        .job-failed {{ border-left: 3px solid #cc3300; }}
        .score {{ display: inline-block; background: #222; border-radius: 4px; padding: 4px 10px; margin: 4px; font-size: 0.9rem; }}
        .score-value {{ color: #76b900; font-weight: bold; }}
    </style></head><body>
    <h1>⚡ RAG Eval Service</h1>
    <h2>Collections</h2>
    <table><tr><th>Collection</th><th>Size</th><th>Action</th></tr>{collection_rows}</table>
    <h2>Jobs</h2>
    <div id="jobs">{existing_jobs if existing_jobs else 'No jobs yet.'}</div>
    <script>
        async function runEval(collection) {{
            const resp = await fetch('/eval/' + collection, {{method: 'POST'}});
            const data = await resp.json();
            pollJob(data.job_id, collection);
        }}
        async function pollJob(jobId, collection) {{
            const resp = await fetch('/eval/job/' + jobId);
            const job = await resp.json();
            renderJob(jobId, collection, job);
            if (job.status !== 'completed' && job.status !== 'failed')
                setTimeout(() => pollJob(jobId, collection), 3000);
        }}
        function renderJob(jobId, collection, job) {{
            let div = document.getElementById('job-' + jobId);
            if (!div) {{ div = document.createElement('div'); div.id = 'job-' + jobId; document.getElementById('jobs').prepend(div); }}
            div.className = 'job job-' + job.status;
            let scores = '';
            if (job.scores) for (const [k, v] of Object.entries(job.scores))
                scores += '<span class="score">' + k + ': <span class="score-value">' + v + '</span></span>';
            div.innerHTML = '<strong>' + collection + '</strong>'
                + '<span style="color:#666; font-size:0.8rem; margin-left:10px">' + jobId.slice(0,8) + '</span>'
                + '<br><small style="color:#888">Status: ' + job.status + (job.progress ? ' – ' + job.progress : '') + '</small>'
                + (scores ? '<br><br>' + scores : '')
                + (job.error ? '<br><small style="color:#cc3300">' + job.error + '</small>' : '');
        }}
    </script></body></html>"""


@app.post("/eval/{collection_name}")
async def start_eval(collection_name: str, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())
    await save_job(job_id, {"status": "queued", "collection": collection_name})
    background_tasks.add_task(run_eval_with_db, collection_name, job_id)
    return {"job_id": job_id, "status": "queued"}


async def run_eval_with_db(collection_name: str, job_id: str):
    job_store = {}
    async def update_job(data):
        job_store[job_id] = data
        await save_job(job_id, data)
    await run_eval(collection_name, job_id, job_store, save_callback=update_job)


@app.get("/eval/job/{job_id}")
async def get_job(job_id: str):
    job = await load_job(job_id)
    if not job:
        return {"status": "not_found"}
    return job


@app.get("/jobs")
async def get_all_jobs():
    return await load_all_jobs()


@app.get("/collections")
async def collections():
    return await get_collections()
