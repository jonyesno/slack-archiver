"""tests for configuration loading and validation."""

import os
import tempfile
from pathlib import Path

import pytest
from pydantic import ValidationError

from slack_archiver.config import Config, FilterConfig, OutputConfig, _expand_env_vars, load_config


class TestExpandEnvVars:
    """tests for environment variable expansion."""

    def test_expand_simple_string(self) -> None:
        """test expanding ${VAR} in a simple string."""
        os.environ['TEST_VAR'] = 'test_value'

        result = _expand_env_vars('${TEST_VAR}')

        assert result == 'test_value'

        # cleanup
        del os.environ['TEST_VAR']

    def test_expand_string_with_text_around_var(self) -> None:
        """test expanding ${VAR} with surrounding text."""
        os.environ['TEST_VAR'] = 'middle'

        result = _expand_env_vars('start_${TEST_VAR}_end')

        assert result == 'start_middle_end'

        # cleanup
        del os.environ['TEST_VAR']

    def test_expand_missing_var_keeps_placeholder(self) -> None:
        """test that missing env vars keep the ${VAR} placeholder."""
        # ensure var doesn't exist
        if 'MISSING_VAR' in os.environ:
            del os.environ['MISSING_VAR']

        result = _expand_env_vars('${MISSING_VAR}')

        assert result == '${MISSING_VAR}'

    def test_expand_multiple_vars_in_string(self) -> None:
        """test expanding multiple ${VAR} in one string."""
        os.environ['VAR1'] = 'first'
        os.environ['VAR2'] = 'second'

        result = _expand_env_vars('${VAR1} and ${VAR2}')

        assert result == 'first and second'

        # cleanup
        del os.environ['VAR1']
        del os.environ['VAR2']

    def test_expand_dict_values(self) -> None:
        """test expanding env vars in dictionary values."""
        os.environ['TEST_VAR'] = 'test_value'

        data = {
            'key1': '${TEST_VAR}',
            'key2': 'normal_value',
            'key3': 'prefix_${TEST_VAR}_suffix'
        }

        result = _expand_env_vars(data)

        assert result['key1'] == 'test_value'
        assert result['key2'] == 'normal_value'
        assert result['key3'] == 'prefix_test_value_suffix'

        # cleanup
        del os.environ['TEST_VAR']

    def test_expand_list_items(self) -> None:
        """test expanding env vars in list items."""
        os.environ['TEST_VAR'] = 'test_value'

        data = ['${TEST_VAR}', 'normal', 'prefix_${TEST_VAR}']

        result = _expand_env_vars(data)

        assert result[0] == 'test_value'
        assert result[1] == 'normal'
        assert result[2] == 'prefix_test_value'

        # cleanup
        del os.environ['TEST_VAR']

    def test_expand_nested_structures(self) -> None:
        """test expanding env vars in nested dicts and lists."""
        os.environ['TEST_VAR'] = 'test_value'

        data = {
            'top': '${TEST_VAR}',
            'nested': {
                'inner': '${TEST_VAR}',
                'list': ['${TEST_VAR}', 'normal']
            },
            'list': [
                {'key': '${TEST_VAR}'}
            ]
        }

        result = _expand_env_vars(data)

        assert result['top'] == 'test_value'
        assert result['nested']['inner'] == 'test_value'
        assert result['nested']['list'][0] == 'test_value'
        assert result['list'][0]['key'] == 'test_value'

        # cleanup
        del os.environ['TEST_VAR']

    def test_expand_non_strings_unchanged(self) -> None:
        """test that non-string values are left unchanged."""
        data = {
            'int': 123,
            'float': 45.67,
            'bool': True,
            'none': None
        }

        result = _expand_env_vars(data)

        assert result['int'] == 123
        assert result['float'] == 45.67
        assert result['bool'] is True
        assert result['none'] is None

    def test_expand_empty_string(self) -> None:
        """test expanding empty string."""
        result = _expand_env_vars('')
        assert result == ''

    def test_expand_no_variables(self) -> None:
        """test string with no ${VAR} patterns."""
        result = _expand_env_vars('just a normal string')
        assert result == 'just a normal string'


class TestFilterConfigValidation:
    """tests for filter config validation."""

    def test_channel_filter_requires_channels(self) -> None:
        """test that channel filter requires non-empty channels list."""
        with pytest.raises(ValueError, match="channel filter must specify at least one channel"):
            FilterConfig(type="channel", channels=[])

    def test_channel_filter_with_none_channels(self) -> None:
        """test that channel filter with None channels raises error."""
        with pytest.raises(ValueError, match="channel filter must specify at least one channel"):
            FilterConfig(type="channel", channels=None)

    def test_contains_filter_requires_text(self) -> None:
        """test that contains filter requires text field."""
        with pytest.raises(ValueError, match="contains filter must specify text to match"):
            FilterConfig(type="contains", text=None)

    def test_contains_filter_with_empty_text(self) -> None:
        """test that contains filter with empty text raises error."""
        with pytest.raises(ValueError, match="contains filter must specify text to match"):
            FilterConfig(type="contains", text="")

    def test_valid_channel_filter(self) -> None:
        """test creating valid channel filter."""
        config = FilterConfig(type="channel", channels=["general", "random"])
        assert config.type == "channel"
        assert config.channels == ["general", "random"]

    def test_valid_contains_filter(self) -> None:
        """test creating valid contains filter."""
        config = FilterConfig(type="contains", text="urgent")
        assert config.type == "contains"
        assert config.text == "urgent"

    def test_contains_filter_with_channels(self) -> None:
        """test contains filter can have optional channels restriction."""
        config = FilterConfig(type="contains", text="urgent", channels=["support"])
        assert config.type == "contains"
        assert config.text == "urgent"
        assert config.channels == ["support"]


class TestOutputConfigValidation:
    """tests for output config validation."""

    def test_smtp_output_requires_all_fields(self) -> None:
        """test that smtp output requires all smtp fields."""
        with pytest.raises(ValueError, match="smtp output must specify"):
            OutputConfig(
                type="smtp",
                recipient="test@example.com",
                sender="sender@example.com",
                smtp_host="smtp.example.com",
                smtp_port=587,
                smtp_username="user",
                # missing smtp_password
            )

    def test_valid_smtp_output(self) -> None:
        """test creating valid smtp output config."""
        config = OutputConfig(
            type="smtp",
            recipient="test@example.com",
            sender="sender@example.com",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="user",
            smtp_password="pass"
        )
        assert config.type == "smtp"
        assert config.smtp_host == "smtp.example.com"

    def test_valid_text_output(self) -> None:
        """test creating valid text output config."""
        config = OutputConfig(type="text")
        assert config.type == "text"


class TestLoadConfig:
    """tests for loading config from yaml file."""

    def test_load_config_file_not_found(self) -> None:
        """test that missing config file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError, match="config file not found"):
            load_config("nonexistent.yaml")

    def test_load_config_with_env_vars(self) -> None:
        """test loading config with environment variable substitution."""
        os.environ['TEST_TOKEN'] = 'secret-token-123'
        os.environ['TEST_PASSWORD'] = 'secret-pass-456'

        # create temporary config file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("""
slack:
  bot_token: ${TEST_TOKEN}
  app_token: xapp-test

filters:
  - type: contains
    text: "test"

cache:
  ttl_seconds: 3600
  max_size: 1000

outputs:
  - type: text

log_level: INFO
""")
            config_file = f.name

        try:
            config = load_config(config_file)

            # verify env var was expanded
            assert config.slack.bot_token == 'secret-token-123'
            assert config.slack.app_token == 'xapp-test'
        finally:
            # cleanup
            Path(config_file).unlink()
            del os.environ['TEST_TOKEN']
            del os.environ['TEST_PASSWORD']

    def test_load_config_invalid_yaml(self) -> None:
        """test that invalid yaml structure raises validation error."""
        # create temporary config file with invalid structure
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("""
slack:
  bot_token: test
  # missing app_token

filters:
  - type: contains
    text: "test"

cache:
  ttl_seconds: 3600
  max_size: 1000

outputs:
  - type: text

log_level: INFO
""")
            config_file = f.name

        try:
            with pytest.raises(ValidationError):
                load_config(config_file)
        finally:
            # cleanup
            Path(config_file).unlink()
