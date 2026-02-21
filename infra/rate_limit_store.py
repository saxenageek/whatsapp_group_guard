from collections import defaultdict
from datetime import date
from typing import Dict


class RateLimitStore:
    """
    Simple per-day in-memory store.
    Swap out for Redis / DB if you need multiple processes.
    """
    def __init__(self) -> None:
        self._counts: Dict[str, int] = defaultdict(int)
        self._current_day: date = date.today()

    def increment_and_get(self, user_id: str) -> int:
        today = date.today()
        if today != self._current_day:
            self._counts.clear()
            self._current_day = today
        self._counts[user_id] += 1
        return self._counts[user_id]
