"""Logging setup."""

from __future__ import annotations

import logging
import sys

from loguru import logger


def get_logger():
    return logger


def setup_logging(log_level: str, log_format: str = "text") -> None:
    logger.remove()
    if log_format == "json":
        logger.add(sys.stdout, level=log_level.upper(), serialize=True)
    else:
        logger.add(
            sys.stdout,
            level=log_level.upper(),
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
        )
    logging.getLogger().handlers.clear()
    logging.getLogger().setLevel(getattr(logging, log_level.upper(), logging.INFO))
