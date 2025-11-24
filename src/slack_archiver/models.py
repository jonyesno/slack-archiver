from pydantic import BaseModel


class ProcessedMessage(BaseModel):
    """a message that has been filtered and resolved."""

    timestamp: str
    channel_name: str
    user_name: str
    text: str

