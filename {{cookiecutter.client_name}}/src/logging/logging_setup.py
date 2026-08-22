"""Logging — setup_logging(settings), correlation context."""

from __future__ import annotations

import logging
import sys
from contextlib import contextmanager
from typing import Iterator

from loguru import logger

from src.configs.app_settings import AppSettings

_configured = False


def get_logger():
    return logger


def setup_logging(settings: AppSettings) -> None:
    global _configured
    if _configured:
        return
    logger.remove()
    level = settings.log_level.upper()
    if settings.log_format == "json":
        logger.add(sys.stdout, level=level, serialize=True)
    else:
        logger.add(
            sys.stdout,
            level=level,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
        )
    logging.getLogger().handlers.clear()
    logging.getLogger().setLevel(getattr(logging, level, logging.INFO))

    class InterceptHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            try:
                lvl = logger.level(record.levelname).name
            except ValueError:
                lvl = record.levelno
            logger.opt(depth=6, exception=record.exc_info).log(lvl, record.getMessage())

    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
    logger.configure(
        extra={
            "service": settings.service_name,
            "environment": settings.environment.value,
        }
    )
    _configured = True


@contextmanager
def logging_context(correlation_id: str) -> Iterator[None]:
    with logger.contextualize(correlation_id=correlation_id):
        yield
