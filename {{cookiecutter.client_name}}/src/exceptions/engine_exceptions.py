"""Engine exceptions."""

from __future__ import annotations


class EngineError(Exception):
    """Base engine error."""


class CheckpointNotFoundError(EngineError):
    """Raised when a checkpoint / config slot is incomplete."""


class AppException(Exception):
    """HTTP-mapped application error."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
