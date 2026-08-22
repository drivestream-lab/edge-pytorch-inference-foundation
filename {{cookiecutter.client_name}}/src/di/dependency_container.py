"""DI container."""

from __future__ import annotations

from typing import TypeVar

from injector import Injector

from src.business_services.inference_runner_service import InferenceRunnerService
from src.business_services.lifecycle_service import LifecycleService
from src.business_services.metrics_reduce_service import MetricsReduceService
from src.di.modules.services_module import (
    BusinessServicesModule,
    ConfigModule,
    InfraModule,
)

T = TypeVar("T")

_container: Injector | None = None

_BUSINESS_SERVICE_TYPES: tuple[type, ...] = (
    LifecycleService,
    MetricsReduceService,
    InferenceRunnerService,
)
_INFRA_SERVICE_TYPES: tuple[type, ...] = ()


def configure_container() -> Injector:
    global _container
    _container = Injector([ConfigModule(), InfraModule(), BusinessServicesModule()])
    return _container


def get_container() -> Injector:
    if _container is None:
        raise RuntimeError("Container not configured")
    return _container


def provide_service(service_type: type[T]) -> T:
    return get_container().get(service_type)


async def initialize_all_services(container: Injector) -> None:
    for cls in _INFRA_SERVICE_TYPES:
        await container.get(cls).initialize()
    for cls in _BUSINESS_SERVICE_TYPES:
        await container.get(cls).initialize()


async def close_all_services(container: Injector) -> None:
    for cls in reversed(_BUSINESS_SERVICE_TYPES):
        await container.get(cls).close()
    for cls in reversed(_INFRA_SERVICE_TYPES):
        await container.get(cls).close()
