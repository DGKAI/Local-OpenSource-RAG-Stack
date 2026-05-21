#!/bin/sh
apk add --no-cache curl
while true; do
  sleep 30
  RESPONSE=$(curl -sf http://ollama:11434/api/tags)
  if [ -z "$RESPONSE" ]; then
    echo "[watchdog] Ollama unresponsive - restarting..."
    curl -sf --unix-socket /var/run/docker.sock \
      -X POST http://localhost/containers/rag-system-ollama-1/restart
    echo "[watchdog] Restart triggered"
  else
    echo "[watchdog] Ollama healthy"
  fi
done
