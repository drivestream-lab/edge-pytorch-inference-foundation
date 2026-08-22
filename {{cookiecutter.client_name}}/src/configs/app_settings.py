"""Settings bags — HOST/PORT listen; MODEL_/INPUT_/ROS_ prefixes."""

from __future__ import annotations

from enum import StrEnum

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.configs.base_settings import get_settings


class EnvironmentType(StrEnum):
    LOCAL = "local"
    LAB = "lab"
    EDGE = "edge"


class InputSourceType(StrEnum):
    NONE = "none"
    FILE = "file"
    ROS = "ros"


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    host: str = Field(default="0.0.0.0", description="HTTP listen host")
    port: int = Field(default={{cookiecutter.port}}, description="HTTP listen port")
    log_level: str = Field(default="INFO", description="Log level")
    log_format: str = Field(default="text", description="text or json")
    log_to_console: bool = Field(default=True, description="Log to stdout")
    environment: EnvironmentType = Field(
        default=EnvironmentType.LOCAL, description="Deployment environment"
    )
    loop_interval_s: float = Field(default=1.0, description="Runner loop sleep seconds")
    initial_active_version: str | None = Field(
        default=None,
        description="Warm-start version if slot complete; unset = empty-legal boot",
    )
    service_name: str = Field(
        default="{{ cookiecutter.client_name }}", description="Structured log service name"
    )

    @classmethod
    def get_instance(cls) -> AppSettings:
        return get_settings(cls)


class ModelSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_prefix="MODEL_",
    )

    name: str = Field(default="{{ cookiecutter.model_name }}", description="Model name label")
    checkpoints_path: str = Field(
        default="./model_checkpoints", description="Root for weight blobs"
    )
    configs_path: str = Field(
        default="./model_configs", description="Root for versioned config.yaml"
    )
    weights_filename: str = Field(default="weights.pt", description="Artifact name in version dir")
    config_filename: str = Field(default="config.yaml", description="Config name in version dir")

    @classmethod
    def get_instance(cls) -> ModelSettings:
        return get_settings(cls)


class InputSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_prefix="INPUT_",
    )

    source: InputSourceType = Field(default=InputSourceType.NONE, description="none | file | ros")
    data_path: str = Field(default="./data/lab_frames", description="File input directory")
    glob: str = Field(default="*", description="Glob under data_path")

    @classmethod
    def get_instance(cls) -> InputSettings:
        return get_settings(cls)


class RosSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_prefix="ROS_",
    )

    input_topic: str = Field(default="", description="Fused input topic")
    ip: str = Field(default="", description="ROS network identity")
    domain_id: int = Field(default=0, description="ROS_DOMAIN_ID")
    output_topic: str = Field(default="", description="Labelled publish; empty = off")

    @classmethod
    def get_instance(cls) -> RosSettings:
        return get_settings(cls)
