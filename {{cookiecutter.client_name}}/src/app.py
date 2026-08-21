"""Composition root."""

from __future__ import annotations

from injector import Injector

from src.di.dependency_container import configure_container


def create_engine() -> Injector:
    return configure_container()
