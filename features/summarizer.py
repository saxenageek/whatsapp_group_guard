from dataclasses import dataclass
from typing import Optional

from domain.models import Message

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None  # type: ignore[assignment]


@dataclass
class SummarizerConfig:
    enabled: bool = True
    min_length: int = 100
    max_output_tokens: int = 120
    model: str = "gpt-4o-mini"  # or gpt-4.1-mini etc.


class MessageSummarizer:
    def __init__(self, config: SummarizerConfig) -> None:
        self.config = config
        if self.config.enabled and OpenAI is None:
            raise RuntimeError(
                "openai package not installed. Run `pip install openai` "
                "or disable summarization."
            )
        self._client = OpenAI() if self.config.enabled else None

    async def maybe_summarize(self, message: Message) -> Optional[str]:
        """
        Returns a short summary if the message is longer than min_length.
        Otherwise returns None.
        """
        if not self.config.enabled:
            return None

        if len(message.text or "") <= self.config.min_length:
            return None

        assert self._client is not None

        response = self._client.responses.create(
            model=self.config.model,
            input=(
                "Summarize the following WhatsApp message in 2–3 short bullet points. "
                "Preserve key dates, decisions, and links. "
                "Avoid emojis.\n\n"
                f"{message.text}"
            ),
            max_output_tokens=self.config.max_output_tokens,
        )

        # `output_text` is provided by the official client to get the combined text.
        return response.output_text
