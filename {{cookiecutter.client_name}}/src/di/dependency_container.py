"""DI container and modules."""

from __future__ import annotations

from typing import TypeVar

from injector import Binder, Injector, Module, singleton

from src.business_services.inference_runner_service import InferenceRunnerService
from src.business_services.lifecycle_service import LifecycleService
from src.business_services.metrics_reduce_service import MetricsReduceService
from src.infra_services.metrics_server_service import MetricsServerService

T = TypeVar("T")

_container: Injector | None = None


class ConfigModule(Module):
    def configure(self, binder: Binder) -> None:
        return None


class InfraModule(Module):
    def configure(self, binder: Binder) -> None:
        binder.bind(MetricsServerService, to=MetricsServerService, scope=singleton)


class BusinessServicesModule(Module):
    def configure(self, binder: Binder) -> None:
        binder.bind(LifecycleService, to=LifecycleService, scope=singleton)
        binder.bind(MetricsReduceService, to=MetricsReduceService, scope=singleton)
        binder.bind(InferenceRunnerService, to=InferenceRunnerService, scope=singleton)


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
    await container.get(MetricsServerService).initialize()
    await container.get(LifecycleService).initialize()
    await container.get(MetricsReduceService).initialize()
    await container.get(InferenceRunnerService).initialize()


async def close_all_services(container: Injector) -> None:
    await container.get(InferenceRunnerService).close()
    await container.get(MetricsReduceService).close()
    await container.get(LifecycleService).close()
    await container.get(MetricsServerService).close()
