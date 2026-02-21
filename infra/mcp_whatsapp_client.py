import sys
import os
from contextlib import AsyncExitStack
from datetime import datetime
from typing import Any, ClassVar, List

from mcp import ClientSession, StdioServerParameters  # pip install mcp
from mcp.client.stdio import stdio_client

from domain.models import Message


class WhatsAppMCPClient:
    """
    Thin wrapper over a WhatsApp MCP server.

    Assumes the server exposes tools such as:
      - list_messages(chat_id, since, limit)
      - send_message(chat_id, text, reply_to)
      - delete_message(chat_id, message_id)   # optional

    You *must* align tool names and argument structures with the actual
    WhatsApp MCP server you use (e.g. lharries/whatsapp-mcp or GreenAPI-based
    whatsapp-mcp-server). :contentReference[oaicite:12]{index=12}
    """

    client_session: ClassVar[ClientSession]

    def __init__(self, server_path: str) -> None:
        self.server_path = server_path
        self.exit_stack = AsyncExitStack()

    async def __aenter__(self) -> "WhatsAppMCPClient":
        # Launch the MCP server script in a cross-platform way.
        # On Windows don't run via a shell; pass the Python executable directly.
        if os.name == "nt":
            server_params = StdioServerParameters(
                command=sys.executable,
                args=[self.server_path],
                env=None,
            )
        else:
            # Use the interpreter directly on POSIX as well (avoids depending on sh).
            server_params = StdioServerParameters(
                command=sys.executable,
                args=[self.server_path],
                env=None,
            )

        read, write = await self.exit_stack.enter_async_context(
            stdio_client(server=server_params)
        )
        type(self).client_session = await self.exit_stack.enter_async_context(
            ClientSession(read, write)
        )
        await self.client_session.initialize()
        return self

    async def __aexit__(self, *_) -> None:
        await self.exit_stack.aclose()

    async def fetch_new_messages(
        self,
        chat_id: str,
        since_unix_ms: int,
        limit: int = 50,
    ) -> List[Message]:
        """
        Map the MCP `list_messages` tool output into our Message model.
        """
        result = await self.client_session.call_tool(
            name="list_messages",  # UPDATE to your tool name
            arguments={
                "chat_id": chat_id,
                "since": since_unix_ms,
                "limit": limit,
            },
        )

        messages: List[Message] = []
        for item in result.content:
            raw = getattr(item, "data", item)

            messages.append(
                Message(
                    id=raw["id"],
                    chat_id=raw["chat_id"],
                    sender_id=raw["sender_id"],
                    sender_name=raw.get("sender_name", raw["sender_id"]),
                    text=raw.get("text", ""),
                    timestamp=datetime.fromtimestamp(raw["timestamp"] / 1000),
                    is_forwarded=raw.get("is_forwarded", False),
                    is_from_me=raw.get("from_me", False),
                )
            )

        return messages

    async def send_text(
        self, chat_id: str, text: str, reply_to_message_id: str | None = None
    ) -> Any:
        return await self.client_session.call_tool(
            name="send_message",  # UPDATE to your tool name
            arguments={
                "chat_id": chat_id,
                "text": text,
                "reply_to": reply_to_message_id,
            },
        )

    async def delete_message(self, chat_id: str, message_id: str) -> None:
        """
        Only works if the MCP server exposes a delete_message tool
        that wraps your WhatsApp BSP's delete API. :contentReference[oaicite:13]{index=13}
        """
        try:
            await self.client_session.call_tool(
                name="delete_message",  # UPDATE if needed
                arguments={"chat_id": chat_id, "message_id": message_id},
            )
        except Exception:
            # If not supported, just ignore.
            pass
