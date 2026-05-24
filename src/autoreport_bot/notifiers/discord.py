"""Discord Webhook notifier."""

from __future__ import annotations

import os
from typing import Any

import httpx

from autoreport_bot.notifiers.base import BaseNotifier, DeliveryResult

_MAX_DISCORD_LEN = 2000


class DiscordNotifier(BaseNotifier):
    """Posts a message to a Discord channel via a webhook."""

    def __init__(
        self,
        channel_name: str,
        webhook_env: str,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.channel_name = channel_name
        self.webhook_env = webhook_env
        self._http = http_client

    def deliver(self, blocks: list[dict[str, Any]], markdown: str) -> DeliveryResult:
        webhook_url = os.environ.get(self.webhook_env)
        if not webhook_url:
            return DeliveryResult(
                success=False,
                channel=self.channel_name,
                message=f"Webhook env var '{self.webhook_env}' is not set",
            )

        # Discord uses plain content — truncate if needed
        content = markdown[:_MAX_DISCORD_LEN]
        payload = {"content": content}
        client = self._http or httpx.Client(timeout=15.0)
        try:
            resp = client.post(webhook_url, json=payload)
            resp.raise_for_status()
            return DeliveryResult(success=True, channel=self.channel_name, message="ok")
        except httpx.HTTPError as exc:
            return DeliveryResult(
                success=False,
                channel=self.channel_name,
                message=str(exc),
            )
