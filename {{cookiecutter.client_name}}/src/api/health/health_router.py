"""Liveness — 200 even with no model."""

from __future__ import annotations

from fastapi import APIRouter

from src.models.lifecycle_models import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")
