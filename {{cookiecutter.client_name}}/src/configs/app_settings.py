"""Application settings."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    model_name: str = "{{ cookiecutter.model_name }}"
    model_checkpoints_path: str = "./model_checkpoints"
    initial_active_version: str = "1"
    metrics_host: str = "0.0.0.0"
    metrics_port: int = {{ cookiecutter.metrics_port }}
    backend: str = "demo"
    log_level: str = "INFO"
    log_format: str = "text"
    class_names: str = Field(default="class_a,class_b,class_c")
    evidence_enabled: bool = False

    def class_name_list(self) -> list[str]:
        return [part.strip() for part in self.class_names.split(",") if part.strip()]

    @classmethod
    def get_instance(cls) -> AppSettings:
        return _get_settings()


@lru_cache(maxsize=1)
def _get_settings() -> AppSettings:
    return AppSettings()


def load_settings() -> AppSettings:
    return AppSettings.get_instance()
