from dataclasses import dataclass
from datetime import date
from typing import Optional, Set

from domain.models import Message
from infra.rate_limit_store import RateLimitStore


@dataclass
class RateLimiterConfig:
    max_messages_per_user_per_day: int = 20
    generic_reply: str = (
        "You’ve reached today’s message limit in this group. "
        "Please continue tomorrow. 🙏"
    )


class RateLimiter:
    def __init__(self, store: RateLimitStore, config: RateLimiterConfig) -> None:
        self.store = store
        self.config = config
        self._notified_users: Set[str] = set()
        self._current_day: date = date.today()

    def _reset_if_new_day(self) -> None:
        today = date.today()
        if today != self._current_day:
            self._current_day = today
            self._notified_users.clear()

    def handle_message(self, message: Message) -> tuple[bool, Optional[str]]:
        """
        Returns (blocked, reply_text).

        - blocked=True -> don't process this message further.
        - reply_text -> send this once when the user hits the limit.
        """
        if message.is_from_me:
            return False, None  # don't rate-limit your bot

        self._reset_if_new_day()

        count = self.store.increment_and_get(message.sender_id)
        if count <= self.config.max_messages_per_user_per_day:
            return False, None

        if message.sender_id not in self._notified_users:
            self._notified_users.add(message.sender_id)
            return True, self.config.generic_reply

        # Already told them; silently drop.
        return True, None
