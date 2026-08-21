"""InferenceBackend protocol and demo implementation."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Protocol

from src.models.lifecycle_models import ClassStats, InferenceFrame, InferenceResult


class InferenceBackend(Protocol):
    def load(self, model_name: str, version: str, checkpoints_root: Path) -> None: ...

    def infer(self, frame: InferenceFrame) -> InferenceResult: ...

    def class_names(self) -> list[str]: ...


class DemoInferenceBackend:
    """Synthetic backend for laptop / CI — same metric reducers as real backends."""

    def __init__(self, class_names: list[str]) -> None:
        self._class_names = class_names
        self._model_name = ""
        self._version = ""

    def load(self, model_name: str, version: str, checkpoints_root: Path) -> None:
        version_dir = checkpoints_root / model_name / version
        version_dir.mkdir(parents=True, exist_ok=True)
        self._model_name = model_name
        self._version = version

    def infer(self, frame: InferenceFrame) -> InferenceResult:
        n = max(len(self._class_names), 1)
        counts = {name: 1.0 / n for name in self._class_names}
        # Demo: one "unit" distributed evenly — scaffold documents unit.
        fractions = {name: 1.0 / n for name in self._class_names}
        confidence = {name: 0.5 for name in self._class_names}
        return InferenceResult(
            inference_id=str(uuid.uuid4()),
            class_stats=ClassStats(
                counts=counts, fractions=fractions, confidence_means=confidence
            ),
            payload={"frame_id": frame.frame_id, "backend": "demo"},
        )

    def class_names(self) -> list[str]:
        return list(self._class_names)


class PytorchStubBackend:
    """Product replaces load/infer with real weights."""

    def __init__(self, class_names: list[str]) -> None:
        self._class_names = class_names

    def load(self, model_name: str, version: str, checkpoints_root: Path) -> None:
        version_dir = checkpoints_root / model_name / version
        if not version_dir.is_dir():
            raise FileNotFoundError(f"Checkpoint directory not found: {version_dir}")

    def infer(self, frame: InferenceFrame) -> InferenceResult:
        raise NotImplementedError("Replace PytorchStubBackend.infer with product model code")

    def class_names(self) -> list[str]:
        return list(self._class_names)
