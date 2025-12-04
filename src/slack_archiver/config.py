import logging
import os
import re
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field, model_validator


class SlackConfig(BaseModel):
    """slack connection configuration."""

    bot_token: str
    app_token: str


class FilterConfig(BaseModel):
    """filter configuration."""

    type: Literal["channel", "contains"]
    text: str | None = None
    channels: list[str] | None = None

    @model_validator(mode='after')
    def validate_filter_fields(self) -> 'FilterConfig':
        """validate that filter has required fields based on type."""
        # channel filter must have non-empty channels list
        if self.type == "channel":
            if not self.channels or len(self.channels) == 0:
                raise ValueError("channel filter must specify at least one channel")

        # contains filter must have text
        if self.type == "contains":
            if not self.text:
                raise ValueError("contains filter must specify text to match")

        return self


class CacheConfig(BaseModel):
    """cache configuration."""

    ttl_seconds: int = Field(default=3600, gt=0)
    max_size: int = Field(default=1000, gt=0)

class OutputConfig(BaseModel):
    """output handler configuration."""

    type: Literal["text", "gmail", "smtp"]
    recipient: str | None = None
    sender: str | None = None
    smtp_host: str | None = None
    smtp_port: int | None = None
    smtp_username: str | None = None
    smtp_password: str | None = None
    use_starttls: bool | None = False
    credentials_file: str | None = None

    @model_validator(mode='after')
    def validate_output_fields(self) -> 'OutputConfig':
        if self.type == "gmail":
            if not all([self.recipient, self.sender]):
                raise ValueError("gmail output must specify recipient and sender addresses")
        if self.type == "smtp":
            if not all([
                    self.recipient,
                    self.sender,
                    self.smtp_host,
                    self.smtp_port,
                    self.smtp_username,
                    self.smtp_password]):
                raise ValueError("smtp output must specify recipient and sender addresses along with smtp_{hostname,port,username,password}")
        return self

class Config(BaseModel):
    """root configuration."""

    slack: SlackConfig
    filters: list[FilterConfig]
    cache: CacheConfig
    outputs: list[OutputConfig]
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"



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

    data = _expand_env_vars(data)

    return Config(**data)

def _expand_env_vars(data: Any) -> Any:
    """expand env names in yaml to their values"""
    if isinstance(data, dict):
        return {k: _expand_env_vars(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [_expand_env_vars(item) for item in data]
    elif isinstance(data, str):
        # replace ${ENV_VAR} if it exists, otherwise leave it as-is
        return re.sub(
            r'\$\{(\w+)\}',
            lambda m: os.getenv(m.group(1), m.group(0)),
            data
        )
    else:
        return data

