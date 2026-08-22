"""Inference runner — idle when no active version; reloads on version change."""

from __future__ import annotations

import time

from injector import inject

from src.backends.base import InferenceBackend, NullInferenceBackend
from src.business_services.base_business_service import BaseBusinessService
from src.business_services.lifecycle_service import LifecycleService
from src.business_services.metrics_reduce_service import MetricsReduceService
from src.configs.app_settings import AppSettings
from src.io.sources.base import EvidenceSink, InputSource, NullEvidenceSink, NullInputSource
from src.logging import get_logger

logger = get_logger()


class InferenceRunnerService(BaseBusinessService):
    @inject
    def __init__(self, lifecycle: LifecycleService, metrics_reduce: MetricsReduceService) -> None:
        super().__init__()
        self._app = AppSettings.get_instance()
        self._lifecycle = lifecycle
        self._metrics_reduce = metrics_reduce
        self._backend: InferenceBackend = NullInferenceBackend()
        self._source: InputSource = NullInputSource()
        self._sink: EvidenceSink = NullEvidenceSink()
        self._loaded_version: str | None = None
        self._frames = 0
        self._window_start = time.monotonic()

    async def initialize(self) -> None:
        snap = self._lifecycle.snapshot()
        if snap.active_version is not None:
            self._ensure_backend_loaded(snap.active_version)
        await super().initialize()

    def _ensure_backend_loaded(self, version: str) -> None:
        if self._loaded_version == version:
            return
        config = self._lifecycle.read_version_config(version)
        self._backend.load(
            self._lifecycle.model_name,
            version,
            self._lifecycle.checkpoints_root,
            self._lifecycle.configs_root,
            config,
        )
        self._loaded_version = version
        self.logger.info("Backend loaded", version=version)

    def notify_version_changed(self) -> None:
        """Call after load/promote so the next loop reloads weights."""
        snap = self._lifecycle.snapshot()
        if snap.active_version is None:
            self._loaded_version = None
            return
        self._ensure_backend_loaded(snap.active_version)

    def run_once(self) -> None:
        snap = self._lifecycle.snapshot()
        if snap.active_version is None:
            return
        if self._loaded_version != snap.active_version:
            self._ensure_backend_loaded(snap.active_version)

        frame = self._source.next()
        if frame is None:
            return
        t0 = time.perf_counter()
        try:
            result = self._backend.infer(frame)
        except NotImplementedError:
            self.logger.warning("Backend infer not implemented — idle frame skipped")
            return
        latency_ms = (time.perf_counter() - t0) * 1000.0
        self._frames += 1
        elapsed = max(time.monotonic() - self._window_start, 1e-6)
        fps = self._frames / elapsed
        self._metrics_reduce.publish_ops(latency_ms, fps, 0.0)
        self._metrics_reduce.publish_result_stats(
            snap.model, snap.active_version, result.class_stats
        )
        self._sink.emit(frame, result)
