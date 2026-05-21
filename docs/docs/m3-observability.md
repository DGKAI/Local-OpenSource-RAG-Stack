# M3 – Observability

The observability module provides full visibility into LLM behavior, system resources, and GPU performance.

## Services

### LiteLLM
LLM proxy that sits between OpenWebUI and Ollama. All LLM calls pass through LiteLLM, enabling tracing.

- Port: `4000`
- Config: `m3-observability/litellm_config.yaml`
- `drop_params: true` — drops unsupported parameters (e.g. `n`) for Ollama compatibility

### Phoenix
LLM observability platform. Stores and visualizes all LLM traces — inputs, outputs, latency, token counts.

- Port: `6006` (UI), `4317` (OTLP traces)
- Every chat message in OpenWebUI creates a trace in Phoenix

### Prometheus
Metrics collection. Scrapes all services every 5 seconds.

- Port: `9090`
- Scrape targets: node-exporter, dcgm-exporter, ollama, embedding, litellm

### Grafana
Metrics visualization. Single dashboard covers CPU, RAM, Network, Disk, and GPU.

- Port: `3001`
- Dashboard: `DGX Spark – Full Stack Overview` (auto-provisioned)
- Refresh: 5 seconds

### Node Exporter
System metrics: CPU, memory, disk, network.

- Port: `9100`

### DCGM Exporter
NVIDIA GPU metrics: utilization, temperature, power draw, SM clock, PCIe health.

- Port: `9400`

## Dashboard Sections

The Grafana dashboard is organized into collapsible sections:

| Section | Panels |
|---------|--------|
| System Overview | CPU %, RAM %, Disk %, GPU % gauges |
| CPU | Usage history, load average |
| Memory | Used/free/cache history |
| Network | Rx/Tx history |
| Disk | Read/write history |
| GPU Overview | Utilization, VRAM, temperature, power gauges |
| GPU Utilization Over Time | Util %, memory bandwidth % |
| GPU Thermal & Power | Temperature history, power draw |
| GPU Clock & Energy | SM clock, energy consumption rate |
| PCIe Health | Replay counter |

## Viewing LLM Traces

1. Open Phoenix at `http://<STACK_HOST>:6006`
2. Select a project
3. Browse traces — each trace shows the full prompt, response, latency, and token usage
