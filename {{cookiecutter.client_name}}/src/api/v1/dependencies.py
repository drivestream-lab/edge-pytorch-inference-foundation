"""API dependencies."""

from __future__ import annotations

from src.business_services.inference_runner_service import InferenceRunnerService
from src.business_services.lifecycle_service import LifecycleService
from src.di.dependency_container import provide_service


def get_lifecycle_service() -> LifecycleService:
    return provide_service(LifecycleService)


def get_inference_runner_service() -> InferenceRunnerService:
    return provide_service(InferenceRunnerService)
