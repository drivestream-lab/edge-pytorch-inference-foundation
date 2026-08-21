"""Input sources and evidence sinks."""

from __future__ import annotations

import time
import uuid
from typing import Protocol

from src.models.lifecycle_models import InferenceFrame, InferenceResult


class InputSource(Protocol):
    def next(self) -> InferenceFrame | None: ...


class EvidenceSink(Protocol):
    def emit(self, frame: InferenceFrame, result: InferenceResult) -> None: ...


class NullInputSource:
    def next(self) -> InferenceFrame | None:
        return None


class SyntheticInputSource:
    """Emits a synthetic frame on each call for demo loops."""

    def next(self) -> InferenceFrame | None:
        return InferenceFrame(
            frame_id=str(uuid.uuid4()),
            timestamp_unix_s=time.time(),
            payload={},
        )


class NullEvidenceSink:
    def emit(self, frame: InferenceFrame, result: InferenceResult) -> None:
        return None
