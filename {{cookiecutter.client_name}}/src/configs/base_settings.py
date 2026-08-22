"""Shared settings helpers — get_instance() singleton, not injected."""

from __future__ import annotations

from functools import lru_cache
from typing import TypeVar

from pydantic_settings import BaseSettings

T = TypeVar("T", bound=BaseSettings)


@lru_cache(maxsize=32)
def _cached_settings(cls: type[BaseSettings]) -> BaseSettings:
    return cls()


def get_settings(cls: type[T]) -> T:
    return _cached_settings(cls)  # type: ignore[return-value]


def clear_settings_cache() -> None:
    _cached_settings.cache_clear()
