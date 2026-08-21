"""Inference runner — source → backend → observability → optional evidence."""

from __future__ import annotations

import time
from pathlib import Path

from injector import inject

from src.backends.base import DemoInferenceBackend, InferenceBackend, PytorchStubBackend
from src.business_services.lifecycle_service import BaseBusinessService, LifecycleService
from src.business_services.metrics_reduce_service import MetricsReduceService
from src.configs.app_settings import AppSettings
from src.io.sources.base import EvidenceSink, InputSource, NullEvidenceSink, SyntheticInputSource
from src.models.lifecycle_models import BackendType


class InferenceRunnerService(BaseBusinessService):
    @inject
    def __init__(self, lifecycle: LifecycleService, metrics_reduce: MetricsReduceService) -> None:
        super().__init__()
        self._settings = AppSettings.get_instance()
        self._lifecycle = lifecycle
        self._metrics_reduce = metrics_reduce
        self._backend: InferenceBackend = self._build_backend()
        self._source: InputSource = SyntheticInputSource()
        self._sink: EvidenceSink = NullEvidenceSink()
        self._frames = 0
        self._window_start = time.monotonic()

    def _build_backend(self) -> InferenceBackend:
        names = self._settings.class_name_list()
        if self._settings.backend == BackendType.PYTORCH.value:
            return PytorchStubBackend(names)
        return DemoInferenceBackend(names)

    async def initialize(self) -> None:
        snap = self._lifecycle.snapshot()
        root = Path(self._settings.model_checkpoints_path)
        self._backend.load(snap.model, snap.active_version, root)
        await super().initialize()

    def run_once(self) -> None:
        frame = self._source.next()
        if frame is None:
            return
        t0 = time.perf_counter()
        result = self._backend.infer(frame)
        latency_ms = (time.perf_counter() - t0) * 1000.0
        self._frames += 1
        elapsed = max(time.monotonic() - self._window_start, 1e-6)
        fps = self._frames / elapsed
        snap = self._lifecycle.snapshot()
        self._metrics_reduce.publish_ops(latency_ms, fps, 0.0)
        self._metrics_reduce.publish_result_stats(
            snap.model, snap.active_version, result.class_stats
        )
        if self._settings.evidence_enabled:
            self._sink.emit(frame, result)
