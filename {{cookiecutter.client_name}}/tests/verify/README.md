# Verify

Empty-legal:

```bash
make run
curl -sf localhost:{{ cookiecutter.port }}/health
curl -sf localhost:{{ cookiecutter.port }}/metrics | grep -v edge_model_role_info{.*active || true
```

After placing `weights.pt` + `config.yaml` for a version:

```bash
curl -sf -X POST localhost:{{ cookiecutter.port }}/api/v1/load \
  -H 'Content-Type: application/json' \
  -d '{"version":"1"}'
```
