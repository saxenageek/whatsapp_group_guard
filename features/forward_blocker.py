from dataclasses import dataclass
from typing import Optional

from domain.models import Message


@dataclass
class ForwardBlockerConfig:
    delete_forwarded: bool = True
    warning_message: str = (
        "Forwarded messages are not allowed in this group. "
        "Please share original content only. 🙅‍♂️"
    )


class ForwardBlocker:
    def __init__(self, config: ForwardBlockerConfig) -> None:
        self.config = config

    def handle_message(self, message: Message) -> tuple[bool, Optional[str], bool]:
        """
        Returns (should_block, reply_text, should_delete).

        - should_block: stop further processing of this message.
        - reply_text: optional warning to send.
        - should_delete: whether to call the delete API (if supported).
        """
        if not message.is_forwarded:
            return False, None, False

        return True, self.config.warning_message, self.config.delete_forwarded
