"""Ops and class-stat Prometheus gauges."""

from __future__ import annotations

from prometheus_client import Gauge

from src.models.lifecycle_models import ClassStats

edge_inference_latency_ms = Gauge(
    "edge_inference_latency_ms",
    "Inference latency in milliseconds for the last frame.",
)

edge_inference_fps = Gauge(
    "edge_inference_fps",
    "Approximate inference frames per second.",
)

edge_inference_frame_drop_ratio = Gauge(
    "edge_inference_frame_drop_ratio",
    "Dropped / attempted frames in the current window.",
)

edge_gpu_memory_used_bytes = Gauge(
    "edge_gpu_memory_used_bytes",
    "GPU memory used in bytes (0 if unavailable).",
    ["device"],
)

edge_system_memory_used_bytes = Gauge(
    "edge_system_memory_used_bytes",
    "System memory used in bytes.",
)

edge_inference_class_count = Gauge(
    "edge_inference_class_count",
    "Per-class prediction count (unit documented by scaffold).",
    ["model", "version", "class_name"],
)

edge_inference_class_fraction = Gauge(
    "edge_inference_class_fraction",
    "Per-class prediction fraction of the frame.",
    ["model", "version", "class_name"],
)

edge_inference_class_confidence_mean = Gauge(
    "edge_inference_class_confidence_mean",
    "Mean confidence for predictions of this class.",
    ["model", "version", "class_name"],
)


def publish_class_stats(model: str, version: str, stats: ClassStats) -> None:
    for class_name, count in stats.counts.items():
        edge_inference_class_count.labels(
            model=model, version=version, class_name=class_name
        ).set(count)
    for class_name, fraction in stats.fractions.items():
        edge_inference_class_fraction.labels(
            model=model, version=version, class_name=class_name
        ).set(fraction)
    for class_name, confidence in stats.confidence_means.items():
        edge_inference_class_confidence_mean.labels(
            model=model, version=version, class_name=class_name
        ).set(confidence)
