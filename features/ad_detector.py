from dataclasses import dataclass
import re
from typing import Optional, Tuple

from domain.models import Message


@dataclass
class AdDetectorConfig:
    detection_keywords: tuple = (
        "buy",
        "sale",
        "discount",
        "cheap",
        "deal",
        "limited time",
        "order now",
        "contact",
        "call",
        "whatsapp",
    )
    detect_urls: bool = True
    detect_phone_numbers: bool = True
    delete_ads: bool = True
    warning_message: str = (
        "Advertising is not allowed in this group. "
        "Please keep discussions relevant. 🚫"
    )


class AdDetector:
    PHONE_RE = re.compile(r"(?:\+?\d{7,15}|\d{3}[-.\s]\d{3}[-.\s]\d{4})")
    URL_RE = re.compile(r"https?://|www\.|\.com|\.net|\.io|\.co\b", re.IGNORECASE)

    def __init__(self, config: AdDetectorConfig | None = None) -> None:
        self.config = config or AdDetectorConfig()

    def _looks_like_ad(self, text: str) -> bool:
        t = (text or "").lower()
        for kw in self.config.detection_keywords:
            if kw in t:
                return True

        if self.config.detect_urls and self.URL_RE.search(t):
            return True

        if self.config.detect_phone_numbers and self.PHONE_RE.search(t):
            return True

        return False

    def handle_message(self, message: Message) -> Tuple[bool, Optional[str], bool]:
        """
        Returns (should_block, reply_text, should_delete).
        """
        if not (message.text and message.text.strip()):
            return False, None, False

        if self._looks_like_ad(message.text):
            return True, self.config.warning_message, self.config.delete_ads

        return False, None, False
