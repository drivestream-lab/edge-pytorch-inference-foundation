"""Observability gauges for lifecycle roles."""

from __future__ import annotations

from dataclasses import dataclass, field

from prometheus_client import Gauge

from src.models.lifecycle_models import LifecycleSnapshot, ModelRoleType

METRIC_NAME = "edge_model_role_info"

edge_model_role_info = Gauge(
    METRIC_NAME,
    "Model version currently loaded with the given role (active or shadow).",
    ["model", "version", "role"],
)


@dataclass
class ActiveVersionReporter:
    model_name: str
    _active_version: str | None = None
    _shadow_version: str | None = None
    _last_known_good_version: str | None = None
    _published: set[tuple[str, str, str]] = field(default_factory=set)

    def set_active(self, version: str) -> None:
        self._active_version = version
        self._refresh_metrics()

    def set_shadow(self, version: str | None) -> None:
        self._shadow_version = version
        self._refresh_metrics()

    def set_last_known_good(self, version: str) -> None:
        self._last_known_good_version = version

    def clear_shadow(self) -> None:
        self._shadow_version = None
        self._refresh_metrics()

    def snapshot(self) -> LifecycleSnapshot:
        if self._active_version is None:
            raise RuntimeError("No active version has been set")
        lkg = self._last_known_good_version or self._active_version
        return LifecycleSnapshot(
            model=self.model_name,
            active_version=self._active_version,
            shadow_version=self._shadow_version,
            last_known_good_version=lkg,
        )

    def _refresh_metrics(self) -> None:
        desired: set[tuple[str, str, str]] = set()
        if self._active_version is not None:
            desired.add((self.model_name, self._active_version, ModelRoleType.ACTIVE.value))
        if self._shadow_version is not None:
            desired.add((self.model_name, self._shadow_version, ModelRoleType.SHADOW.value))

        for labelset in self._published - desired:
            model, version, role = labelset
            edge_model_role_info.labels(model=model, version=version, role=role).set(0)

        for labelset in desired:
            model, version, role = labelset
            edge_model_role_info.labels(model=model, version=version, role=role).set(1)

        self._published = desired
