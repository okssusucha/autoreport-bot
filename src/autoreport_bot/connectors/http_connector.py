"""HTTP/JSON endpoint connector."""

from __future__ import annotations

from typing import Any

import httpx

from autoreport_bot.connectors.base import BaseConnector, DataRecord


class HttpConnector(BaseConnector):
    """Fetches JSON data from an HTTP endpoint."""

    def __init__(
        self,
        name: str,
        url: str,
        headers: dict[str, str] | None = None,
        timeout: float = 15.0,
    ) -> None:
        super().__init__(name)
        self.url = url
        self.headers = headers or {}
        self.timeout = timeout

    def fetch(self) -> list[DataRecord]:
        response = httpx.get(self.url, headers=self.headers, timeout=self.timeout)
        response.raise_for_status()
        raw: Any = response.json()

        if isinstance(raw, list):
            items = raw
        elif isinstance(raw, dict):
            # Support common envelope patterns: {"data": [...], "items": [...], ...}
            for key in ("data", "items", "results", "records"):
                if key in raw and isinstance(raw[key], list):
                    items = raw[key]
                    break
            else:
                items = [raw]
        else:
            items = [{"value": raw}]

        return [DataRecord(source=self.name, data=item) for item in items]
