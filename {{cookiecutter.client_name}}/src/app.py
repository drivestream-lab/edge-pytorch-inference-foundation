"""FastAPI composition root."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.api.health.health_router import router as health_router
from src.api.metrics_routes import router as metrics_router
from src.api.v1 import api_v1_router
from src.business_services.inference_runner_service import InferenceRunnerService
from src.configs.app_settings import AppSettings
from src.di.dependency_container import (
    close_all_services,
    configure_container,
    initialize_all_services,
    provide_service,
)
from src.exceptions.engine_exceptions import AppException
from src.logging import get_logger, setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = AppSettings.get_instance()
    setup_logging(settings)
    logger = get_logger()
    container = configure_container()
    await initialize_all_services(container)
    runner = provide_service(InferenceRunnerService)
    stop = asyncio.Event()

    async def _loop() -> None:
        while not stop.is_set():
            runner.run_once()
            await asyncio.sleep(settings.loop_interval_s)

    task = asyncio.create_task(_loop())
    logger.info(
        "Inference engine started",
        host=settings.host,
        port=settings.port,
    )
    try:
        yield
    finally:
        stop.set()
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        await close_all_services(container)


def create_app() -> FastAPI:
    app = FastAPI(title="{{ cookiecutter.client_name }}", lifespan=lifespan)
    app.include_router(health_router)
    app.include_router(metrics_router)
    app.include_router(api_v1_router, prefix="/api/v1")

    @app.exception_handler(AppException)
    async def app_exception_handler(_request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    return app
