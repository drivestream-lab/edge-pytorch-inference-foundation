"""Lifecycle service — active/shadow/LKG and role gauges."""

from __future__ import annotations

from pathlib import Path

from injector import inject

from src.configs.app_settings import AppSettings
from src.contract.active_version import ActiveVersionReporter
from src.exceptions.engine_exceptions import CheckpointNotFoundError
from src.logging import get_logger
from src.models.lifecycle_models import LifecycleSnapshot

logger = get_logger()


class BaseBusinessService:
    def __init__(self) -> None:
        self.logger = get_logger()
        self._initialized = False

    async def initialize(self) -> None:
        self._initialized = True

    async def close(self) -> None:
        self._initialized = False

    async def health_check(self) -> bool:
        return self._initialized


class LifecycleService(BaseBusinessService):
    @inject
    def __init__(self) -> None:
        super().__init__()
        self._settings = AppSettings.get_instance()
        self._reporter = ActiveVersionReporter(model_name=self._settings.model_name)
        self._checkpoints_root = Path(self._settings.model_checkpoints_path)

    async def initialize(self) -> None:
        version = self._settings.initial_active_version
        version_dir = self._checkpoints_root / self._settings.model_name / version
        version_dir.mkdir(parents=True, exist_ok=True)
        self._reporter.set_active(version)
        self._reporter.set_last_known_good(version)
        self.logger.info(
            "Lifecycle active version set",
            model=self._settings.model_name,
            version=version,
        )
        await super().initialize()

    def load_shadow(self, version: str) -> None:
        version_dir = self._checkpoints_root / self._settings.model_name / version
        if not version_dir.is_dir():
            raise CheckpointNotFoundError(f"Shadow version directory not found: {version_dir}")
        active = self._reporter._active_version
        if active == version:
            raise ValueError(f"Version {version} is already active")
        self._reporter.set_shadow(version)

    def promote(self) -> LifecycleSnapshot:
        shadow = self._reporter._shadow_version
        if shadow is None:
            raise RuntimeError("No shadow version loaded")
        previous = self._reporter._active_version
        if previous is None:
            raise RuntimeError("No active version set")
        self._reporter.set_last_known_good(previous)
        self._reporter.set_active(shadow)
        self._reporter.clear_shadow()
        return self._reporter.snapshot()

    def revert(self) -> LifecycleSnapshot:
        lkg = self._reporter._last_known_good_version
        if lkg is None:
            raise RuntimeError("No last-known-good version recorded")
        self._reporter.set_active(lkg)
        self._reporter.clear_shadow()
        return self._reporter.snapshot()

    def snapshot(self) -> LifecycleSnapshot:
        return self._reporter.snapshot()

    @property
    def reporter(self) -> ActiveVersionReporter:
        return self._reporter
