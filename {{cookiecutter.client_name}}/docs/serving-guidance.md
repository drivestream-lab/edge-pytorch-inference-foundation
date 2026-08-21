# Serving guidance

## Checkpoints

```text
model_checkpoints/
  <model_name>/
    <version>/
      weights.pt   # or product-defined artifact name
```

## Observability

Scrape `http://<host>:<METRICS_PORT>/metrics`.

Lifecycle gauge shape (agent seam):

```text
edge_model_role_info{model="...",version="...",role="active|shadow"} 1
```

Ops and optional class/score reductions are updated by the runner. Demo backend
uses the same names without GPU.

## Evidence

Default `NullEvidenceSink`. Product implements `EvidenceSink` when needed.
