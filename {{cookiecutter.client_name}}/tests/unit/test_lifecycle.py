"""Unit tests — empty-legal lifecycle and HTTP seam."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.configs.base_settings import clear_settings_cache
from src.contract.active_version import ActiveVersionReporter
from src.exceptions.engine_exceptions import AppException
from src.models.lifecycle_models import ModelVersionConfig


@pytest.fixture(autouse=True)
def clear_settings_cache_fixture() -> None:
    clear_settings_cache()


def test_active_version_reporter_empty_snapshot() -> None:
    reporter = ActiveVersionReporter(model_name="example_model")
    snap = reporter.snapshot()
    assert snap.active_version is None
    assert snap.shadow_version is None


def test_slot_complete_and_load(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MODEL_CHECKPOINTS_PATH", str(tmp_path / "ckpts"))
    monkeypatch.setenv("MODEL_CONFIGS_PATH", str(tmp_path / "cfgs"))
    monkeypatch.setenv("MODEL_NAME", "example_model")
    monkeypatch.delenv("INITIAL_ACTIVE_VERSION", raising=False)
    clear_settings_cache()

    from src.business_services.lifecycle_service import LifecycleService

    svc = LifecycleService()
    version = "1"
    ckpt = tmp_path / "ckpts" / "example_model" / version
    cfg = tmp_path / "cfgs" / "example_model" / version
    ckpt.mkdir(parents=True)
    cfg.mkdir(parents=True)
    (ckpt / "weights.pt").write_bytes(b"fake")
    (cfg / "config.yaml").write_text("class_names:\n  - a\n  - b\n", encoding="utf-8")

    assert svc.slot_is_complete(version)
    config = svc.read_version_config(version)
    assert config == ModelVersionConfig(class_names=["a", "b"])
    snap = svc.load_active(version)
    assert snap.active_version == "1"


def test_load_incomplete_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MODEL_CHECKPOINTS_PATH", str(tmp_path / "ckpts"))
    monkeypatch.setenv("MODEL_CONFIGS_PATH", str(tmp_path / "cfgs"))
    monkeypatch.setenv("MODEL_NAME", "example_model")
    clear_settings_cache()

    from src.business_services.lifecycle_service import LifecycleService

    svc = LifecycleService()
    with pytest.raises(AppException) as exc:
        svc.load_active("1")
    assert exc.value.status_code == 404


def test_health_and_metrics_empty_boot(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("INITIAL_ACTIVE_VERSION", raising=False)
    clear_settings_cache()

    from src.app import create_app
    from src.business_services.lifecycle_service import LifecycleService
    from src.di.dependency_container import provide_service

    with TestClient(create_app()) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/health").json()["status"] == "ok"
        metrics = client.get("/metrics")
        assert metrics.status_code == 200
        assert "text/plain" in metrics.headers.get("content-type", "")
        snap = provide_service(LifecycleService).snapshot()
        assert snap.active_version is None
