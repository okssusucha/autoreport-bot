"""JSON file connector."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from autoreport_bot.connectors.base import BaseConnector, DataRecord


class JsonConnector(BaseConnector):
    """Reads records from a JSON file (list of objects or a single object)."""

    def __init__(self, name: str, path: str | Path) -> None:
        super().__init__(name)
        self.path = Path(path)

    def fetch(self) -> list[DataRecord]:
        with open(self.path, encoding="utf-8") as f:
            raw: Any = json.load(f)

        if isinstance(raw, list):
            items = raw
        elif isinstance(raw, dict):
            items = [raw]
        else:
            items = [{"value": raw}]

        return [DataRecord(source=self.name, data=item) for item in items]
