"""Lifecycle slot commands at /api/v1."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from src.api.v1.dependencies import get_inference_runner_service, get_lifecycle_service
from src.business_services.inference_runner_service import InferenceRunnerService
from src.business_services.lifecycle_service import LifecycleService
from src.models.lifecycle_models import LifecycleSnapshot, LoadVersionRequest

router = APIRouter(tags=["lifecycle"])


@router.post("/load", response_model=LifecycleSnapshot)
def load_version(
    body: LoadVersionRequest,
    lifecycle: LifecycleService = Depends(get_lifecycle_service),
    runner: InferenceRunnerService = Depends(get_inference_runner_service),
) -> LifecycleSnapshot:
    snap = lifecycle.load_active(body.version)
    runner.notify_version_changed()
    return snap


@router.post("/shadow", response_model=LifecycleSnapshot)
def shadow_version(
    body: LoadVersionRequest,
    lifecycle: LifecycleService = Depends(get_lifecycle_service),
) -> LifecycleSnapshot:
    return lifecycle.load_shadow(body.version)


@router.post("/promote", response_model=LifecycleSnapshot)
def promote(
    lifecycle: LifecycleService = Depends(get_lifecycle_service),
    runner: InferenceRunnerService = Depends(get_inference_runner_service),
) -> LifecycleSnapshot:
    snap = lifecycle.promote()
    runner.notify_version_changed()
    return snap
