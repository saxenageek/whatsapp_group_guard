from dataclasses import dataclass
from typing import Any, Dict, Optional

import httpx


@dataclass
class GreenAPIConfig:
    instance_id: Optional[str] = None
    token: Optional[str] = None
    base_url: str = "https://api.green-api.com"


class GreenAPIClient:
    """Minimal Green API HTTP client using `httpx`.

    Notes:
    - Green API endpoints and payloads may vary by provider version. The
      implementation below follows the common pattern used by public
      Green API docs, but you should verify the exact endpoint paths for
      your installation / account and adjust `base_url` or method bodies
      accordingly.
    - This wrapper exposes `send_message`, `delete_message`, and a generic
      `call` helper for additional endpoints.
    """

    def __init__(self, config: GreenAPIConfig | None = None) -> None:
        self.config = config or GreenAPIConfig()
        if not (self.config.instance_id and self.config.token):
            raise RuntimeError(
                "GreenAPI instance_id and token must be provided in config"
            )
        self._client = httpx.AsyncClient(timeout=15.0)

    def _endpoint(self, path: str) -> str:
        # Typical path style: /waInstance{instanceId}/{method}/{token}
        return f"{self.config.base_url}/waInstance{self.config.instance_id}/{path}/{self.config.token}"

    async def send_message(self, chat_id: str, text: str) -> Dict[str, Any]:
        """Send a text message via Green API.

        chat_id usually looks like: '123456789@c.us' for groups or
        '123456789@c.us' for users depending on the API expectations.
        """
        url = self._endpoint("sendMessage")
        payload = {"chatId": chat_id, "message": text}
        resp = await self._client.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()

    async def delete_message(self, chat_id: str, message_id: str) -> Dict[str, Any]:
        """Delete a message. Endpoint name may differ depending on provider."""
        url = self._endpoint("deleteMessage")
        payload = {"chatId": chat_id, "messageId": message_id}
        resp = await self._client.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()

    async def call(self, method: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generic call to a Green API method.

        Example: client.call("sendMessage", {"chatId": "...", "message": "..."})
        """
        url = self._endpoint(method)
        resp = await self._client.post(url, json=data)
        resp.raise_for_status()
        return resp.json()

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "GreenAPIClient":
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self.close()
