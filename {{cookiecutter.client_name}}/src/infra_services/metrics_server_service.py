"""Infra base and metrics HTTP server."""

from __future__ import annotations

from prometheus_client import start_http_server

from src.configs.app_settings import AppSettings
from src.logging import get_logger

logger = get_logger()


class BaseInfraService:
    def __init__(self) -> None:
        self.logger = get_logger()
        self._initialized = False

    async def initialize(self) -> None:
        self._initialized = True

    async def close(self) -> None:
        self._initialized = False

    async def health_check(self) -> bool:
        return self._initialized


class MetricsServerService(BaseInfraService):
    def __init__(self) -> None:
        super().__init__()
        self._settings = AppSettings.get_instance()

    async def initialize(self) -> None:
        start_http_server(self._settings.metrics_port, addr=self._settings.metrics_host)
        self.logger.info(
            "Prometheus metrics server listening",
            host=self._settings.metrics_host,
            port=self._settings.metrics_port,
        )
        await super().initialize()
