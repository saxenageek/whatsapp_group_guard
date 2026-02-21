from dataclasses import dataclass
from datetime import datetime


@dataclass
class Message:
    id: str
    chat_id: str
    sender_id: str
    sender_name: str
    text: str
    timestamp: datetime
    is_forwarded: bool = False
    is_from_me: bool = False
