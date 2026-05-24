"""CSV file connector."""

from __future__ import annotations

import csv
from pathlib import Path

from autoreport_bot.connectors.base import BaseConnector, DataRecord


class CsvConnector(BaseConnector):
    """Reads records from a CSV file."""

    def __init__(self, name: str, path: str | Path) -> None:
        super().__init__(name)
        self.path = Path(path)

    def fetch(self) -> list[DataRecord]:
        records: list[DataRecord] = []
        with open(self.path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(DataRecord(source=self.name, data=dict(row)))
        return records
