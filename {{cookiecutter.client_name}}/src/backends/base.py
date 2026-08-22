"""InferenceBackend protocol and Null backend (no weights)."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from src.models.lifecycle_models import InferenceFrame, InferenceResult, ModelVersionConfig


class InferenceBackend(Protocol):
    def load(
        self,
        model_name: str,
        version: str,
        checkpoints_root: Path,
        configs_root: Path,
        version_config: ModelVersionConfig,
    ) -> None: ...

    def infer(self, frame: InferenceFrame) -> InferenceResult: ...

    def class_names(self) -> list[str]: ...


class NullInferenceBackend:
    """Loaded only after product replaces this with a real backend."""

    def __init__(self) -> None:
        self._class_names: list[str] = []
        self._loaded = False

    def load(
        self,
        model_name: str,
        version: str,
        checkpoints_root: Path,
        configs_root: Path,
        version_config: ModelVersionConfig,
    ) -> None:
        weights = checkpoints_root / model_name / version / "weights.pt"
        if not weights.is_file():
            raise FileNotFoundError(f"Missing weights artifact: {weights}")
        self._class_names = list(version_config.class_names)
        self._loaded = True

    def infer(self, frame: InferenceFrame) -> InferenceResult:
        raise NotImplementedError(
            "Replace NullInferenceBackend with a product InferenceBackend before inferring"
        )

    def class_names(self) -> list[str]:
        return list(self._class_names)
