"""Domain enums and lifecycle DTOs."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class ModelRoleType(StrEnum):
    ACTIVE = "active"
    SHADOW = "shadow"


class BackendType(StrEnum):
    DEMO = "demo"
    PYTORCH = "pytorch"


class LifecycleSnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: str
    active_version: str
    shadow_version: str | None = None
    last_known_good_version: str


class ClassStats(BaseModel):
    model_config = ConfigDict(extra="forbid")

    counts: dict[str, float] = Field(default_factory=dict)
    fractions: dict[str, float] = Field(default_factory=dict)
    confidence_means: dict[str, float] = Field(default_factory=dict)


class InferenceFrame(BaseModel):
    model_config = ConfigDict(extra="forbid")

    frame_id: str
    timestamp_unix_s: float
    payload: dict[str, object] = Field(default_factory=dict)


class InferenceResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    inference_id: str
    class_stats: ClassStats | None = None
    scores: dict[str, float] = Field(default_factory=dict)
    payload: dict[str, object] = Field(default_factory=dict)
