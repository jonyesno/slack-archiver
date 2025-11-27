from slack_archiver.config import FilterConfig
from slack_archiver.filters.base import MessageFilter
from slack_archiver.filters.channel_filter import ChannelFilter
from slack_archiver.filters.composite_filter import CompositeFilter
from slack_archiver.filters.contains_filter import ContainsFilter


class Factory:

    def __init__(self) -> None:
        ...

    def create_filter(self, config: FilterConfig):
        match config.type:
            case "channel":
                return ChannelFilter(channels=config.channels)
            case "contains":
                return ContainsFilter(contains=config.text, channels=config.channels)
            case _:
                raise ValueError(f"unknown filter type: {config.type}")

    def create_composite_filter(self, configs:list[FilterConfig]) -> MessageFilter:
        return CompositeFilter([ self.create_filter(c) for c in configs])

