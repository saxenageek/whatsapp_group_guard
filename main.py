import asyncio
import time
from typing import Optional

from config import AppConfig
from domain.models import Message
from features.rate_limiter import RateLimiter
from features.forward_blocker import ForwardBlocker
from features.ad_detector import AdDetector
from features.summarizer import MessageSummarizer
from infra.mcp_whatsapp_client import WhatsAppMCPClient
from infra.rate_limit_store import RateLimitStore

POLL_INTERVAL_SECONDS = 5  # for a real bot, webhooks > polling


async def process_message(
    msg: Message,
    client: WhatsAppMCPClient,
    rate_limiter: RateLimiter,
    forward_blocker: ForwardBlocker,
    ad_detector: AdDetector,
    summarizer: MessageSummarizer,
) -> None:
    # 1. Rate limiting
    blocked_by_rate, rate_reply = rate_limiter.handle_message(msg)
    if blocked_by_rate:
        if rate_reply:
            await client.send_text(
                chat_id=msg.chat_id,
                text=rate_reply,
                reply_to_message_id=msg.id,
            )
        return

    # 2. No forwards
    blocked, warning_text, should_delete = forward_blocker.handle_message(msg)
    if blocked:
        if should_delete:
            await client.delete_message(chat_id=msg.chat_id, message_id=msg.id)
        if warning_text:
            await client.send_text(
                chat_id=msg.chat_id,
                text=warning_text,
                reply_to_message_id=msg.id,
            )
        return

    # 3. Ads detection
    ad_blocked, ad_warning, ad_should_delete = ad_detector.handle_message(msg)
    if ad_blocked:
        if ad_should_delete:
            await client.delete_message(chat_id=msg.chat_id, message_id=msg.id)
        if ad_warning:
            await client.send_text(
                chat_id=msg.chat_id,
                text=ad_warning,
                reply_to_message_id=msg.id,
            )
        return

    # 4. Summarise long messages (best-effort)
    summary: Optional[str] = await summarizer.maybe_summarize(msg)
    if summary:
        await client.send_text(
            chat_id=msg.chat_id,
            text=f"Summary of the above message:\n\n{summary}",
            reply_to_message_id=msg.id,
        )


async def run_guard(config: AppConfig) -> None:
    store = RateLimitStore()
    rate_limiter = RateLimiter(store, config.rate_limiter)
    forward_blocker = ForwardBlocker(config.forward_blocker)
    ad_detector = AdDetector()
    summarizer = MessageSummarizer(config.summarizer)

    last_seen_ms = int(time.time() * 1000)

    async with WhatsAppMCPClient(config.whatsapp_mcp_server_path) as client:
        while True:
            messages = await client.fetch_new_messages(
                chat_id=config.group_chat_id,
                since_unix_ms=last_seen_ms,
            )

            for msg in messages:
                last_seen_ms = max(last_seen_ms, int(msg.timestamp.timestamp() * 1000))
                await process_message(
                    msg, client, rate_limiter, forward_blocker, ad_detector, summarizer
                )

            await asyncio.sleep(POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    # In practice, load these from env vars / CLI
    app_config = AppConfig(
        group_chat_id="demo-mcp",
        whatsapp_mcp_server_path="./whatsapp-mcp-server/main.py",
    )
    asyncio.run(run_guard(app_config))
