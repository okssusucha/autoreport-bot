"""Base connector interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class DataRecord:
    """A single normalized data record."""

    source: str
    data: dict[str, Any]
    tags: list[str] = field(default_factory=list)


class BaseConnector(ABC):
    """Abstract base for all data source connectors."""

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def fetch(self) -> list[DataRecord]:
        """Fetch and return records from the data source."""
        ...
