# {{ cookiecutter.client_name }}

Generated from `edge-pytorch-inference-foundation`.

```bash
cp .env.example .env
make setup
make check && make test
make run
curl localhost:{{ cookiecutter.metrics_port }}/metrics
```

Pin `edge-inference-engine-rules` at `.cursor/rules` (see foundation README).
