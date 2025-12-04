from slack_archiver.config import FilterConfig
from slack_archiver.filters.base import MessageFilter
from slack_archiver.filters.channel_filter import ChannelFilter
from slack_archiver.filters.composite_filter import CompositeFilter
from slack_archiver.filters.contains_filter import ContainsFilter


def create_filter(config: FilterConfig) -> MessageFilter:
    """create a filter instance from configuration.

    args:
        config: filter configuration object

    returns:
        appropriate filter instance based on config type

    raises:
        ValueError: if filter type is unknown
    """
    match config.type:
        case "channel":
            assert config.channels is not None
            return ChannelFilter(channels=config.channels)
        case "contains":
            assert config.text is not None
            return ContainsFilter(contains=config.text, channels=config.channels)
        case _:
            raise ValueError(f"unknown filter type: {config.type}")

def create_composite_filter(configs:list[FilterConfig]) -> MessageFilter:
    """create a composite filter with OR logic from multiple filter configs.

    args:
        configs: list of filter configurations

    returns:
        composite filter that matches if any child filter matches
    """
    return CompositeFilter([create_filter(c) for c in configs])

