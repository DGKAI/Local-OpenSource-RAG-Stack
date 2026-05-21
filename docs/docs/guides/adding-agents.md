# Adding Agents

This stack provides the infrastructure layer for AI agents. Agents themselves are built as Python applications that connect to the existing services.

## What the Stack Provides

- **LLM API** at `http://localhost:4000/v1` (OpenAI-compatible via LiteLLM)
- **Embedding API** at `http://localhost:8001/v1` (OpenAI-compatible via vLLM)
- **Vector Search** via Postgres pgvector
- **Tracing** via Phoenix (automatic if you use LiteLLM endpoint)

## Building a Simple Agent

```python
from openai import OpenAI

# Connect to local LLM via LiteLLM proxy
client = OpenAI(
    base_url="http://localhost:4000/v1",
    api_key="sk-rag-system"
)

def agent(task: str) -> str:
    response = client.chat.completions.create(
        model="gpt-oss:20b",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": task}
        ]
    )
    return response.choices[0].message.content
```

All calls via the LiteLLM endpoint are automatically traced in Phoenix.

## Adding a New Model for Agents

```bash
# Pull a model optimized for tool use
docker exec rag-system-ollama-1 ollama pull qwen2.5:7b

# Add to LiteLLM config
```

In `m3-observability/litellm_config.yaml`:

```yaml
model_list:
  - model_name: gpt-oss:20b
    litellm_params:
      model: ollama/gpt-oss:20b
      api_base: http://ollama:11434
  - model_name: qwen2.5:7b
    litellm_params:
      model: ollama/qwen2.5:7b
      api_base: http://ollama:11434
```

Then restart LiteLLM:

```bash
docker restart rag-system-litellm-1
```

## Deploying an Agent as a Service

Create a new module (e.g. `m6-agents/`) with:

```
m6-agents/
├── docker-compose.yaml
├── Dockerfile
└── app/
    ├── main.py
    └── requirements.txt
```

Add it to the root `docker-compose.yaml` includes and it starts with the rest of the stack.

## Framework Recommendations

- **LangGraph** — for stateful, multi-step agents with complex control flow
- **CrewAI** — for multi-agent workflows
- **Plain Python** — for simple, focused agents — often the best choice

!!! tip
    Start with plain Python. Add a framework only when you need features it provides.
