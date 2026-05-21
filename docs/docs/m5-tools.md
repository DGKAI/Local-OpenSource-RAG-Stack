# M5 – Tools

The tools module contains infrastructure utilities: the service landing page and the Ollama watchdog.

## Services

### Homepage
Pre-configured service landing page. All services are linked and accessible from one place.

- Port: `8888`
- Config: `m5-tools/homepage/services.yaml`
- Uses `STACK_HOST` from `.env` for all service URLs

To add or modify services, edit `m5-tools/homepage/services.yaml`.

### Ollama Watchdog
Monitors Ollama health and automatically restarts it if it becomes unresponsive. This handles cases where Ollama loses GPU access after system events.

- Checks every 30 seconds via `GET /api/tags`
- Restarts Ollama via Docker socket HTTP API if unresponsive
- Script: `m5-tools/watchdog.sh`

## Watchdog Details

The watchdog communicates with the Docker daemon via Unix socket — no Docker CLI binary required inside the container.

```bash
# Health check
curl -sf http://ollama:11434/api/tags

# Restart via Docker socket
curl -sf --unix-socket /var/run/docker.sock \
  -X POST http://localhost/containers/rag-system-ollama-1/restart
```

!!! note "Container Name"
    The watchdog uses the hardcoded container name `rag-system-ollama-1`. If you change the project name in your Compose setup, update `watchdog.sh` accordingly.
