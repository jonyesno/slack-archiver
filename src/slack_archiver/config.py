import logging
import yaml

from pathlib import Path
from pydantic import BaseModel, Field
from typing import Literal


class SlackConfig(BaseModel):
    """slack connection configuration."""

    bot_token: str
    app_token: str


class FilterConfig(BaseModel):
    """filter configuration."""

    type: Literal["channel", "contains"]
    text: str | None = None
    channels: list[str] | None = None


class CacheConfig(BaseModel):
    """cache configuration."""

    ttl_seconds: int = Field(default=3600, gt=0)
    max_size: int = Field(default=1000, gt=0)


class OutputConfig(BaseModel):
    """output handler configuration."""

    type: Literal["text", "gmail"]
    recipient: str | None = None
    sender: str | None = None
    credentials_file: str | None = None


class Config(BaseModel):
    """root configuration."""

    slack: SlackConfig
    filters: list[FilterConfig]
    cache: CacheConfig
    outputs: list[OutputConfig]
    log_level: Literal[*list(logging.getLevelNamesMapping())]



def load_config(config_file: str = "config.yaml") -> Config:
    """load and validate configuration from yaml file.

    args:
        config_file: path to yaml config file

    returns:
        validated config object

    raises:
        FileNotFoundError: if config file doesn't exist
        ValueError: if config is invalid
    """
    config_path = Path(config_file)

    if not config_path.exists():
        raise FileNotFoundError(f"config file not found: {config_file}")

    with open(config_path) as f:
        data = yaml.safe_load(f)

    return Config(**data)
