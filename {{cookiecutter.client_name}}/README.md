# {{ cookiecutter.client_name }}

Generated from `edge-pytorch-inference-foundation` (empty-legal + HTTP slot seam).

```bash
cp .env.example .env
make setup
make check && make test
make run
curl -s localhost:{{ cookiecutter.port }}/health
curl -s localhost:{{ cookiecutter.port }}/metrics | head
```

Pin `edge-inference-engine-rules` @ `v0.2.0` under `.cursor/rules`.

See `docs/serving-guidance.md` for `/api/v1` and checkpoint/config trees.
