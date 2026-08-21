"""Unit tests for lifecycle and demo backend."""

from __future__ import annotations

from pathlib import Path

from src.backends.base import DemoInferenceBackend
from src.contract.active_version import ActiveVersionReporter
from src.models.lifecycle_models import InferenceFrame


def test_active_version_reporter_sets_active() -> None:
    reporter = ActiveVersionReporter(model_name="example_model")
    reporter.set_active("1")
    reporter.set_last_known_good("1")
    snap = reporter.snapshot()
    assert snap.active_version == "1"
    assert snap.shadow_version is None


def test_demo_backend_infer_returns_class_stats(tmp_path: Path) -> None:
    backend = DemoInferenceBackend(["a", "b"])
    backend.load("example_model", "1", tmp_path)
    frame = InferenceFrame(frame_id="f1", timestamp_unix_s=0.0, payload={})
    result = backend.infer(frame)
    assert result.class_stats is not None
    assert set(result.class_stats.counts) == {"a", "b"}
