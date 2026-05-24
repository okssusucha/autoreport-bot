"""Delivery notifiers (Slack, Discord, dry-run stdout)."""

from autoreport_bot.notifiers.base import BaseNotifier, DeliveryResult
from autoreport_bot.notifiers.discord import DiscordNotifier
from autoreport_bot.notifiers.dry_run import DryRunNotifier
from autoreport_bot.notifiers.slack import SlackNotifier

__all__ = [
    "BaseNotifier",
    "DeliveryResult",
    "SlackNotifier",
    "DiscordNotifier",
    "DryRunNotifier",
]
