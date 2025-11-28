"""tests for main entry point."""

import logging
from unittest.mock import MagicMock, Mock, patch

import pytest

from slack_archiver.config import CacheConfig, Config, FilterConfig, OutputConfig, SlackConfig


class TestMainImports:
    """tests that main module imports correctly."""

    def test_main_imports_without_errors(self) -> None:
        """test that main module imports and has expected functions."""
        from slack_archiver import main

        # verify module loaded
        assert hasattr(main, "main")
        assert hasattr(main, "configure_logging")
        assert callable(main.main)
        assert callable(main.configure_logging)


class TestConfigureLogging:
    """tests for logging configuration."""

    def test_configure_logging_sets_info_level(self) -> None:
        """test that configure_logging sets INFO level correctly."""
        from slack_archiver.main import configure_logging

        configure_logging("INFO")
        logger = logging.getLogger("slack_archiver")
        assert logger.level == logging.INFO

    def test_configure_logging_sets_debug_level(self) -> None:
        """test that configure_logging sets DEBUG level correctly."""
        from slack_archiver.main import configure_logging

        configure_logging("DEBUG")
        logger = logging.getLogger("slack_archiver")
        assert logger.level == logging.DEBUG

    def test_configure_logging_sets_warning_level(self) -> None:
        """test that configure_logging sets WARNING level correctly."""
        from slack_archiver.main import configure_logging

        configure_logging("WARNING")
        logger = logging.getLogger("slack_archiver")
        assert logger.level == logging.WARNING


class TestMainFunction:
    """tests for main() function."""

    @patch("slack_archiver.main.SocketModeHandler")
    @patch("slack_archiver.main.EventReceiver")
    @patch("slack_archiver.main.create_composite_filter")
    @patch("slack_archiver.main.SlackResolver")
    @patch("slack_archiver.main.Cache")
    @patch("slack_archiver.main.WebClient")
    @patch("slack_archiver.main.App")
    @patch("slack_archiver.main.load_config")
    def test_main_initializes_all_components(
        self,
        mock_load_config: Mock,
        mock_app: Mock,
        mock_webclient: Mock,
        mock_cache: Mock,
        mock_resolver: Mock,
        mock_filter: Mock,
        mock_event_receiver: Mock,
        mock_handler: Mock,
    ) -> None:
        """test that main() initializes all required components."""
        from slack_archiver.main import main

        # create minimal valid config
        mock_config = Config(
            slack=SlackConfig(bot_token="xoxb-test", app_token="xapp-test"),
            filters=[FilterConfig(type="contains", text="test")],
            cache=CacheConfig(ttl_seconds=3600, max_size=1000),
            outputs=[OutputConfig(type="text")],
            log_level="INFO",
        )
        mock_load_config.return_value = mock_config

        # make handler.start() raise to exit immediately
        mock_handler_instance = MagicMock()
        mock_handler.return_value = mock_handler_instance
        mock_handler_instance.start.side_effect = KeyboardInterrupt

        # run main
        with pytest.raises(KeyboardInterrupt):
            main()

        # verify everything was initialized
        mock_load_config.assert_called_once_with("config.yaml")
        mock_app.assert_called_once_with(token="xoxb-test")
        mock_webclient.assert_called_once_with(token="xoxb-test")
        mock_cache.assert_called_once_with(ttl_seconds=3600, max_size=1000)
        mock_resolver.assert_called_once()
        mock_filter.assert_called_once()
        mock_event_receiver.assert_called_once()
        mock_handler.assert_called_once()
        mock_handler_instance.start.assert_called_once()

    @patch("slack_archiver.main.SocketModeHandler")
    @patch("slack_archiver.main.EventReceiver")
    @patch("slack_archiver.main.create_composite_filter")
    @patch("slack_archiver.main.SlackResolver")
    @patch("slack_archiver.main.Cache")
    @patch("slack_archiver.main.WebClient")
    @patch("slack_archiver.main.App")
    @patch("slack_archiver.main.load_config")
    def test_main_creates_text_output(
        self,
        mock_load_config: Mock,
        mock_app: Mock,
        mock_webclient: Mock,
        mock_cache: Mock,
        mock_resolver: Mock,
        mock_filter: Mock,
        mock_event_receiver: Mock,
        mock_handler: Mock,
    ) -> None:
        """test that main() creates text output handler."""
        from slack_archiver.main import main

        mock_config = Config(
            slack=SlackConfig(bot_token="xoxb-test", app_token="xapp-test"),
            filters=[FilterConfig(type="contains", text="test")],
            cache=CacheConfig(ttl_seconds=3600, max_size=1000),
            outputs=[OutputConfig(type="text")],
            log_level="INFO",
        )
        mock_load_config.return_value = mock_config

        mock_handler_instance = MagicMock()
        mock_handler.return_value = mock_handler_instance
        mock_handler_instance.start.side_effect = KeyboardInterrupt

        with pytest.raises(KeyboardInterrupt):
            main()

        # verify EventReceiver was called with outputs list
        assert mock_event_receiver.called
        call_kwargs = mock_event_receiver.call_args.kwargs
        assert "outputs" in call_kwargs
        assert len(call_kwargs["outputs"]) == 1

    @patch("slack_archiver.main.SocketModeHandler")
    @patch("slack_archiver.main.EventReceiver")
    @patch("slack_archiver.main.create_composite_filter")
    @patch("slack_archiver.main.SlackResolver")
    @patch("slack_archiver.main.Cache")
    @patch("slack_archiver.main.WebClient")
    @patch("slack_archiver.main.App")
    @patch("slack_archiver.main.load_config")
    @patch("slack_archiver.main.GmailOutput")
    def test_main_creates_gmail_output(
        self,
        mock_gmail_output: Mock,
        mock_load_config: Mock,
        mock_app: Mock,
        mock_webclient: Mock,
        mock_cache: Mock,
        mock_resolver: Mock,
        mock_filter: Mock,
        mock_event_receiver: Mock,
        mock_handler: Mock,
    ) -> None:
        """test that main() creates gmail output handler."""
        from slack_archiver.main import main

        mock_config = Config(
            slack=SlackConfig(bot_token="xoxb-test", app_token="xapp-test"),
            filters=[FilterConfig(type="contains", text="test")],
            cache=CacheConfig(ttl_seconds=3600, max_size=1000),
            outputs=[
                OutputConfig(
                    type="gmail",
                    recipient="recipient@example.com",
                    sender="sender@example.com",
                    credentials_file="creds.json",
                )
            ],
            log_level="INFO",
        )
        mock_load_config.return_value = mock_config

        mock_handler_instance = MagicMock()
        mock_handler.return_value = mock_handler_instance
        mock_handler_instance.start.side_effect = KeyboardInterrupt

        with pytest.raises(KeyboardInterrupt):
            main()

        # verify GmailOutput was created with correct parameters
        mock_gmail_output.assert_called_once_with(
            recipient_email="recipient@example.com",
            sender_email="sender@example.com",
            credentials_file="creds.json",
        )

    @patch("slack_archiver.main.SocketModeHandler")
    @patch("slack_archiver.main.EventReceiver")
    @patch("slack_archiver.main.create_composite_filter")
    @patch("slack_archiver.main.SlackResolver")
    @patch("slack_archiver.main.Cache")
    @patch("slack_archiver.main.WebClient")
    @patch("slack_archiver.main.App")
    @patch("slack_archiver.main.load_config")
    @patch("slack_archiver.main.SmtpOutput")
    def test_main_creates_smtp_output(
        self,
        mock_smtp_output: Mock,
        mock_load_config: Mock,
        mock_app: Mock,
        mock_webclient: Mock,
        mock_cache: Mock,
        mock_resolver: Mock,
        mock_filter: Mock,
        mock_event_receiver: Mock,
        mock_handler: Mock,
    ) -> None:
        """test that main() creates smtp output handler."""
        from slack_archiver.main import main

        mock_config = Config(
            slack=SlackConfig(bot_token="xoxb-test", app_token="xapp-test"),
            filters=[FilterConfig(type="contains", text="test")],
            cache=CacheConfig(ttl_seconds=3600, max_size=1000),
            outputs=[
                OutputConfig(
                    type="smtp",
                    recipient="recipient@example.com",
                    sender="sender@example.com",
                    smtp_host="smtp.example.com",
                    smtp_port=587,
                    smtp_username="user",
                    smtp_password="pass",
                    use_starttls=True,
                )
            ],
            log_level="INFO",
        )
        mock_load_config.return_value = mock_config

        mock_handler_instance = MagicMock()
        mock_handler.return_value = mock_handler_instance
        mock_handler_instance.start.side_effect = KeyboardInterrupt

        with pytest.raises(KeyboardInterrupt):
            main()

        # verify SmtpOutput was created with correct parameters
        mock_smtp_output.assert_called_once_with(
            recipient_email="recipient@example.com",
            sender_email="sender@example.com",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="user",
            smtp_password="pass",
            use_starttls=True,
        )

    @patch("slack_archiver.main.SocketModeHandler")
    @patch("slack_archiver.main.EventReceiver")
    @patch("slack_archiver.main.create_composite_filter")
    @patch("slack_archiver.main.SlackResolver")
    @patch("slack_archiver.main.Cache")
    @patch("slack_archiver.main.WebClient")
    @patch("slack_archiver.main.App")
    @patch("slack_archiver.main.load_config")
    def test_main_creates_multiple_outputs(
        self,
        mock_load_config: Mock,
        mock_app: Mock,
        mock_webclient: Mock,
        mock_cache: Mock,
        mock_resolver: Mock,
        mock_filter: Mock,
        mock_event_receiver: Mock,
        mock_handler: Mock,
    ) -> None:
        """test that main() can create multiple output handlers."""
        from slack_archiver.main import main

        mock_config = Config(
            slack=SlackConfig(bot_token="xoxb-test", app_token="xapp-test"),
            filters=[FilterConfig(type="contains", text="test")],
            cache=CacheConfig(ttl_seconds=3600, max_size=1000),
            outputs=[
                OutputConfig(type="text"),
                OutputConfig(type="text"),
            ],
            log_level="INFO",
        )
        mock_load_config.return_value = mock_config

        mock_handler_instance = MagicMock()
        mock_handler.return_value = mock_handler_instance
        mock_handler_instance.start.side_effect = KeyboardInterrupt

        with pytest.raises(KeyboardInterrupt):
            main()

        # verify EventReceiver was called with multiple outputs
        call_kwargs = mock_event_receiver.call_args.kwargs
        assert len(call_kwargs["outputs"]) == 2

    @patch("slack_archiver.main.load_config")
    def test_main_raises_on_missing_config(self, mock_load_config: Mock) -> None:
        """test that main propagates config file not found error."""
        from slack_archiver.main import main

        mock_load_config.side_effect = FileNotFoundError("config file not found: config.yaml")

        with pytest.raises(FileNotFoundError, match="config file not found"):
            main()

    @patch("slack_archiver.main.SocketModeHandler")
    @patch("slack_archiver.main.EventReceiver")
    @patch("slack_archiver.main.create_composite_filter")
    @patch("slack_archiver.main.SlackResolver")
    @patch("slack_archiver.main.Cache")
    @patch("slack_archiver.main.WebClient")
    @patch("slack_archiver.main.App")
    @patch("slack_archiver.main.load_config")
    def test_main_raises_on_invalid_output_type(
        self,
        mock_load_config: Mock,
        mock_app: Mock,
        mock_webclient: Mock,
        mock_cache: Mock,
        mock_resolver: Mock,
        mock_filter: Mock,
        mock_event_receiver: Mock,
        mock_handler: Mock,
    ) -> None:
        """test that main raises error on unknown output type."""
        from slack_archiver.main import main

        # create config with invalid output type
        # we have to bypass pydantic validation by creating a valid config first
        mock_config = Config(
            slack=SlackConfig(bot_token="xoxb-test", app_token="xapp-test"),
            filters=[FilterConfig(type="contains", text="test")],
            cache=CacheConfig(ttl_seconds=3600, max_size=1000),
            outputs=[OutputConfig(type="text")],
            log_level="INFO",
        )

        # manually change output type to invalid value
        mock_config.outputs[0].type = "invalid"  # type: ignore

        mock_load_config.return_value = mock_config

        with pytest.raises(ValueError, match="unknown output type: invalid"):
            main()

    @patch("slack_archiver.main.SocketModeHandler")
    @patch("slack_archiver.main.EventReceiver")
    @patch("slack_archiver.main.create_composite_filter")
    @patch("slack_archiver.main.SlackResolver")
    @patch("slack_archiver.main.Cache")
    @patch("slack_archiver.main.WebClient")
    @patch("slack_archiver.main.App")
    @patch("slack_archiver.main.load_config")
    def test_main_uses_config_cache_settings(
        self,
        mock_load_config: Mock,
        mock_app: Mock,
        mock_webclient: Mock,
        mock_cache: Mock,
        mock_resolver: Mock,
        mock_filter: Mock,
        mock_event_receiver: Mock,
        mock_handler: Mock,
    ) -> None:
        """test that main uses cache settings from config."""
        from slack_archiver.main import main

        mock_config = Config(
            slack=SlackConfig(bot_token="xoxb-test", app_token="xapp-test"),
            filters=[FilterConfig(type="contains", text="test")],
            cache=CacheConfig(ttl_seconds=7200, max_size=500),
            outputs=[OutputConfig(type="text")],
            log_level="INFO",
        )
        mock_load_config.return_value = mock_config

        mock_handler_instance = MagicMock()
        mock_handler.return_value = mock_handler_instance
        mock_handler_instance.start.side_effect = KeyboardInterrupt

        with pytest.raises(KeyboardInterrupt):
            main()

        # verify cache was created with config values
        mock_cache.assert_called_once_with(ttl_seconds=7200, max_size=500)
