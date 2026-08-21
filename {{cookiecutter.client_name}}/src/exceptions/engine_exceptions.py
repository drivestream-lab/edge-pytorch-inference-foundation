"""Engine exceptions."""

from __future__ import annotations


class EngineError(Exception):
    """Base engine error."""


class CheckpointNotFoundError(EngineError):
    """Raised when a checkpoint version directory is missing."""
