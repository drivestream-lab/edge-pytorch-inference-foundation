"""Lifecycle service — empty-legal boot; load/shadow/promote for HTTP seam."""

from __future__ import annotations

from pathlib import Path

import yaml
from injector import inject

from src.business_services.base_business_service import BaseBusinessService
from src.configs.app_settings import AppSettings, ModelSettings
from src.contract.active_version import ActiveVersionReporter
from src.exceptions.engine_exceptions import AppException, CheckpointNotFoundError
from src.models.lifecycle_models import LifecycleSnapshot, ModelVersionConfig


class LifecycleService(BaseBusinessService):
    @inject
    def __init__(self) -> None:
        super().__init__()
        self._app = AppSettings.get_instance()
        self._model = ModelSettings.get_instance()
        self._reporter = ActiveVersionReporter(model_name=self._model.name)
        self._checkpoints_root = Path(self._model.checkpoints_path)
        self._configs_root = Path(self._model.configs_path)

    async def initialize(self) -> None:
        warm = self._app.initial_active_version
        if warm and self.slot_is_complete(warm):
            self._reporter.set_active(warm)
            self._reporter.set_last_known_good(warm)
            self.logger.info(
                "Warm-start active version",
                model=self._model.name,
                version=warm,
            )
        else:
            self.logger.info("Empty-legal boot — no active version")
        await super().initialize()

    def slot_is_complete(self, version: str) -> bool:
        weights = self._checkpoints_root / self._model.name / version / self._model.weights_filename
        config = self._configs_root / self._model.name / version / self._model.config_filename
        return weights.is_file() and config.is_file()

    def read_version_config(self, version: str) -> ModelVersionConfig:
        path = self._configs_root / self._model.name / version / self._model.config_filename
        if not path.is_file():
            raise CheckpointNotFoundError(f"Missing model config: {path}")
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return ModelVersionConfig.model_validate(data)

    def require_complete_slot(self, version: str) -> ModelVersionConfig:
        if not self.slot_is_complete(version):
            raise AppException(
                f"Incomplete slot for version {version}: need "
                f"{self._model.weights_filename} and {self._model.config_filename}",
                status_code=404,
            )
        return self.read_version_config(version)

    def load_active(self, version: str) -> LifecycleSnapshot:
        self.require_complete_slot(version)
        self._reporter.set_active(version)
        if self._reporter._last_known_good_version is None:
            self._reporter.set_last_known_good(version)
        self.logger.info("Loaded active version", model=self._model.name, version=version)
        return self.snapshot()

    def load_shadow(self, version: str) -> LifecycleSnapshot:
        self.require_complete_slot(version)
        active = self._reporter._active_version
        if active == version:
            raise AppException(f"Version {version} is already active", status_code=409)
        self._reporter.set_shadow(version)
        self.logger.info("Loaded shadow version", model=self._model.name, version=version)
        return self.snapshot()

    def promote(self) -> LifecycleSnapshot:
        shadow = self._reporter._shadow_version
        if shadow is None:
            raise AppException("No shadow version loaded", status_code=409)
        previous = self._reporter._active_version
        if previous is not None:
            self._reporter.set_last_known_good(previous)
        self._reporter.set_active(shadow)
        self._reporter.clear_shadow()
        self.logger.info("Promoted shadow to active", version=shadow)
        return self.snapshot()

    def snapshot(self) -> LifecycleSnapshot:
        return self._reporter.snapshot()

    @property
    def checkpoints_root(self) -> Path:
        return self._checkpoints_root

    @property
    def configs_root(self) -> Path:
        return self._configs_root

    @property
    def model_name(self) -> str:
        return self._model.name
