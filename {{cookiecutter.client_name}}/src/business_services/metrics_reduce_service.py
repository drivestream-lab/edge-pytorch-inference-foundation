"""Metrics reduce service — publish ops and class-stat gauges."""

from __future__ import annotations

import psutil

from src.business_services.lifecycle_service import BaseBusinessService
from src.contract.ops_metrics import (
    edge_gpu_memory_used_bytes,
    edge_inference_fps,
    edge_inference_frame_drop_ratio,
    edge_inference_latency_ms,
    edge_system_memory_used_bytes,
    publish_class_stats,
)
from src.models.lifecycle_models import ClassStats


class MetricsReduceService(BaseBusinessService):
    def publish_ops(self, latency_ms: float, fps: float, drop_ratio: float) -> None:
        edge_inference_latency_ms.set(latency_ms)
        edge_inference_fps.set(fps)
        edge_inference_frame_drop_ratio.set(drop_ratio)
        edge_system_memory_used_bytes.set(psutil.virtual_memory().used)
        edge_gpu_memory_used_bytes.labels(device="none").set(0)

    def publish_result_stats(
        self, model: str, version: str, class_stats: ClassStats | None
    ) -> None:
        if class_stats is None:
            return
        publish_class_stats(model, version, class_stats)
