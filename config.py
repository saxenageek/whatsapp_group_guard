from dataclasses import dataclass

from features.rate_limiter import RateLimiterConfig
from features.forward_blocker import ForwardBlockerConfig
from features.summarizer import SummarizerConfig


@dataclass
class AppConfig:
    group_chat_id: str
    whatsapp_mcp_server_path: str

    rate_limiter: RateLimiterConfig = RateLimiterConfig()
    forward_blocker: ForwardBlockerConfig = ForwardBlockerConfig()
    summarizer: SummarizerConfig = SummarizerConfig()
