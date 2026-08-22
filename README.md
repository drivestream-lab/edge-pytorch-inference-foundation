# edge-pytorch-inference-foundation

**Cookiecutter chassis for edge in-process PyTorch inference engines** — empty-legal
boot, FastAPI HTTP seam (health + Prometheus scrape + `/api/v1` slot commands),
`model_checkpoints/` + `model_configs/`, and plugin seams for product backends.

| | |
|---|---|
| **Template engine** | Cookiecutter |
| **Version** | see [`VERSION`](VERSION) (currently **0.2.0**) · [CHANGELOG](CHANGELOG.md) |
| **License** | [MIT](LICENSE) |
| **Constitution** | Pin **`edge-inference-engine-rules`** @ **v0.2.0** at `.cursor/rules` |
| **Stack** | Python 3.11+ · Poetry · FastAPI · Pydantic v2 · Injector · Prometheus · Loguru |

## Usage

```bash
pip install cookiecutter
cookiecutter gh:drivestream-lab/edge-pytorch-inference-foundation
cd <client_name>
cp .env.example .env
make setup && make check && make test
make run
curl localhost:8002/health
curl localhost:8002/metrics
```

## Related

| Repo | Role |
|------|------|
| [`edge-inference-engine-rules`](https://github.com/drivestream-lab/edge-inference-engine-rules) | Engine constitution |
| [`edge-agent-rules`](https://github.com/drivestream-lab/edge-agent-rules) | Agent — **do not mount** here |

## License

MIT — see [LICENSE](LICENSE).
