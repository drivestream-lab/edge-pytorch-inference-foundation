# edge-pytorch-inference-foundation

**Cookiecutter chassis for edge in-process PyTorch inference engines** — process
loop, versioned `model_checkpoints/`, observability scrape surface, demo
backend, and plugin seams for product backends / I/O.

| | |
|---|---|
| **Template engine** | Cookiecutter |
| **Version** | see [`VERSION`](VERSION) (currently **0.1.0**) · [CHANGELOG](CHANGELOG.md) |
| **License** | [MIT](LICENSE) |
| **Constitution** | Pin **`edge-inference-engine-rules`** at `.cursor/rules` |
| **Stack** | Python 3.11+ · Poetry · Pydantic v2 · Injector · Prometheus · Loguru |

## What this repo is (and is not)

| Owner | This repo | Edge Agent |
|-------|-----------|------------|
| **Model team** | Inference process, checkpoints, shadow/switch helpers, metrics | — |
| **Platform / agent** | — | Scrape, buffer, OTA, MQTT |

This scaffold implements the **engine** side of the agent observability seam.
It does **not** mount `edge-agent-rules` (MQTT/OTA would confuse coding agents).

## Options

| Option | Default | Meaning |
|--------|---------|---------|
| `client_name` | `edge-pytorch-inference` | Project directory and package identity |
| `model_name` | `example_model` | Checkpoint model name |
| `metrics_port` | `8002` | Prometheus scrape port |

## Usage

```bash
pip install cookiecutter
cookiecutter /path/to/edge-pytorch-inference-foundation
```

After generation:

```bash
cd edge-pytorch-inference
cp .env.example .env
make setup
make check && make test
make run
# curl localhost:8002/metrics
```

## Mounting edge-inference-engine-rules

```bash
rm -rf .cursor/rules
git submodule add https://github.com/drivestream-lab/edge-inference-engine-rules.git .cursor/rules
cd .cursor/rules && git checkout v0.1.0 && cd ../..
git add .gitmodules .cursor/rules
git commit -m "Add Edge Inference Engine Cursor rules at .cursor/rules (v0.1.0)"
```

## Related repositories

| Repo | Role |
|------|------|
| [`edge-inference-engine-rules`](https://github.com/drivestream-lab/edge-inference-engine-rules) | Engine constitution — mount at `.cursor/rules` |
| [`edge-agent-rules`](https://github.com/drivestream-lab/edge-agent-rules) | Agent constitution — **do not mount** in engine repos |

## License

MIT — see [LICENSE](LICENSE).
