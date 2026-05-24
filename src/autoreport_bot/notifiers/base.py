"""Base notifier interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class DeliveryResult:
    success: bool
    channel: str
    message: str = ""


class BaseNotifier(ABC):
    """Abstract base for all delivery backends."""

    @abstractmethod
    def deliver(self, blocks: list[dict[str, Any]], markdown: str) -> DeliveryResult:
        """Deliver the report. Implementations choose which format to use."""
        ...
