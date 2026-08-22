# Serving guidance

## Trees

```text
model_checkpoints/<model>/<version>/weights.pt
model_configs/<model>/<version>/config.yaml   # class_names: [...]
```

Load / shadow require **both** files (complete slot).

## HTTP seam (one port)

| Method | Path | Role |
|--------|------|------|
| GET | `/health` | Liveness — 200 with no model |
| GET | `/metrics` | Prometheus text (SSOT for agent) |
| POST | `/api/v1/load` | `{ "version": "1" }` → active |
| POST | `/api/v1/shadow` | stage canary |
| POST | `/api/v1/promote` | shadow → active; runner reloads |

Listen: `HOST` / `PORT` (default {{ cookiecutter.port }}).

Scrape: `http://<host>:<port>/metrics`

## Empty-legal boot

Unset `INITIAL_ACTIVE_VERSION` (or incomplete slot) → no active role gauge.
Runner idles. Place files, then `POST /api/v1/load`.

## Package split

| Package | Owns |
|---------|------|
| `contract/` | Prometheus gauge schema |
| `io/` | InputSource / EvidenceSink adapters |
| `backends/` | InferenceBackend implementations |
| `business_services/` | Lifecycle, runner, reduce |
| `api/` | Chassis HTTP only |
