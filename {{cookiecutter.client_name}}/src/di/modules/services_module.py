from injector import Binder, Module, singleton

from src.business_services.inference_runner_service import InferenceRunnerService
from src.business_services.lifecycle_service import LifecycleService
from src.business_services.metrics_reduce_service import MetricsReduceService


class ConfigModule(Module):
    def configure(self, binder: Binder) -> None:
        return None


class InfraModule(Module):
    def configure(self, binder: Binder) -> None:
        return None


class BusinessServicesModule(Module):
    def configure(self, binder: Binder) -> None:
        binder.bind(LifecycleService, to=LifecycleService, scope=singleton)
        binder.bind(MetricsReduceService, to=MetricsReduceService, scope=singleton)
        binder.bind(InferenceRunnerService, to=InferenceRunnerService, scope=singleton)
