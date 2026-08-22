"""Process entry — uvicorn factory."""

from __future__ import annotations

import uvicorn

from src.configs.app_settings import AppSettings
from src.logging import setup_logging


def main() -> None:
    settings = AppSettings.get_instance()
    setup_logging(settings)
    uvicorn.run(
        "src.app:create_app",
        factory=True,
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
