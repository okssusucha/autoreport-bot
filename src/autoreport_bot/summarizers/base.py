"""Base summarizer interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from autoreport_bot.connectors.base import DataRecord


@dataclass
class SummaryResult:
    """Structured output from a summarizer."""

    title: str
    highlights: list[str]
    action_items: list[str] = field(default_factory=list)
    raw_text: str = ""


class BaseSummarizer(ABC):
    """Abstract base for all summarization backends."""

    @abstractmethod
    def summarize(self, records: list[DataRecord], title: str) -> SummaryResult:
        """Summarize a list of data records into a structured result."""
        ...
