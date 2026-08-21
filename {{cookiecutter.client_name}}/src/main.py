"""Process entry."""

from __future__ import annotations

import asyncio
import signal
import time

from src.app import create_engine
from src.business_services.inference_runner_service import InferenceRunnerService
from src.configs.app_settings import load_settings
from src.di.dependency_container import close_all_services, initialize_all_services, provide_service
from src.logging import get_logger, setup_logging


async def _async_main() -> None:
    settings = load_settings()
    setup_logging(settings.log_level, settings.log_format)
    logger = get_logger()
    container = create_engine()
    await initialize_all_services(container)

    runner = provide_service(InferenceRunnerService)
    running = True

    def _shutdown(signum: int, _frame: object) -> None:
        nonlocal running
        logger.info("Received signal; shutting down", signum=signum)
        running = False

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    logger.info(
        "Inference engine started",
        model=settings.model_name,
        backend=settings.backend,
        metrics_port=settings.metrics_port,
    )

    while running:
        runner.run_once()
        time.sleep(1.0)

    await close_all_services(container)


def main() -> None:
    asyncio.run(_async_main())


if __name__ == "__main__":
    main()
