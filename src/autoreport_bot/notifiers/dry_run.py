"""Dry-run notifier — prints to stdout instead of posting."""

from __future__ import annotations

from typing import Any

from rich.console import Console
from rich.markdown import Markdown

from autoreport_bot.notifiers.base import BaseNotifier, DeliveryResult

_console = Console()


class DryRunNotifier(BaseNotifier):
    """Renders the report to stdout; never makes network calls."""

    def __init__(self, channel_name: str = "stdout") -> None:
        self.channel_name = channel_name

    def deliver(self, blocks: list[dict[str, Any]], markdown: str) -> DeliveryResult:
        _console.rule("[bold cyan]DRY RUN — Report Preview[/bold cyan]")
        _console.print(Markdown(markdown))
        _console.rule()
        return DeliveryResult(success=True, channel=self.channel_name, message="dry-run ok")
