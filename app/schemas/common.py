"""Generic schemas shared across endpoints."""
from pydantic import BaseModel


class Message(BaseModel):
    """Simple message envelope, used for error responses and confirmations."""

    detail: str
