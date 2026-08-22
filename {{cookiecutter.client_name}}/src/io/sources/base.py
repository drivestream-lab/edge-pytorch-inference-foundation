"""Input sources and evidence sinks."""

from __future__ import annotations

from typing import Protocol

from src.models.lifecycle_models import InferenceFrame, InferenceResult


class InputSource(Protocol):
    def next(self) -> InferenceFrame | None: ...


class EvidenceSink(Protocol):
    def emit(self, frame: InferenceFrame, result: InferenceResult) -> None: ...


class NullInputSource:
    def next(self) -> InferenceFrame | None:
        return None


class NullEvidenceSink:
    def emit(self, frame: InferenceFrame, result: InferenceResult) -> None:
        return None
