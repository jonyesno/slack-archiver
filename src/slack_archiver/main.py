import logging

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from slack_archiver.config import load_config
from slack_archiver.events.receiver import EventReceiver
from slack_archiver.filters.factory import create_composite_filter
from slack_archiver.outputs.base import OutputHandler
from slack_archiver.outputs.gmail_output import GmailOutput
from slack_archiver.outputs.smtp_output import SmtpOutput
from slack_archiver.outputs.text_output import TextOutput
from slack_archiver.resolvers.cache import Cache
from slack_archiver.resolvers.slack_resolver import SlackResolver


def configure_logging(level: str) -> None:
    """configure logging for the application.

    sets root logger to INFO to quiet noisy third-party logs,
    then sets slack_archiver logger to the specified level.

    args:
        level: log level name (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    # set root logger to INFO to enquiet noisy third-party logs
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    logging.getLogger("slack_archiver").setLevel(getattr(logging, level))

def main() -> None:
    """main entry point for the slack archiver application.

    loads configuration, initializes components (slack client, cache, resolver,
    filters, and outputs), registers event handlers, and starts the socket mode handler.
    """
    config = load_config("config.yaml")

    configure_logging(level=config.log_level)
    logger = logging.getLogger(__name__)

    bot_token = config.slack.bot_token
    app_token = config.slack.app_token

    cache_ttl = config.cache.ttl_seconds
    cache_max = config.cache.max_size

    app = App(token=bot_token)
    client = WebClient(token=bot_token)
    cache = Cache(ttl_seconds=cache_ttl, max_size=cache_max)

    resolver = SlackResolver(client=client, cache=cache)
    filter = create_composite_filter(configs=config.filters)

    outputs: list[OutputHandler] = []
    for output in config.outputs:
        match output.type:
            case "text":
                outputs.append(TextOutput())
            case "gmail":
                assert output.recipient is not None
                assert output.sender is not None
                assert output.credentials_file is not None
                outputs.append(GmailOutput(recipient_email=output.recipient,
                                           sender_email=output.sender,
                                           credentials_file=output.credentials_file))
            case "smtp":
                assert output.recipient is not None
                assert output.sender is not None
                assert output.smtp_host is not None
                assert output.smtp_port is not None
                assert output.smtp_username is not None
                assert output.smtp_password is not None
                assert output.use_starttls is not None
                outputs.append(SmtpOutput(recipient_email=output.recipient,
                                          sender_email=output.sender,
                                          smtp_host=output.smtp_host,
                                          smtp_port=output.smtp_port,
                                          smtp_username=output.smtp_username,
                                          smtp_password=output.smtp_password,
                                          use_starttls=output.use_starttls))
            case _:
                raise ValueError(f"unknown output type: {output.type}")

    _ = EventReceiver(app=app, message_filter=filter, resolver=resolver, outputs=outputs)

    handler = SocketModeHandler(app, app_token)

    logger.info("starting")
    handler.start()

if __name__ == "__main__":
    main()
