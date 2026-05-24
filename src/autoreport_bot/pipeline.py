"""Main pipeline: fetch → normalize → summarize → render → deliver."""

from __future__ import annotations

import logging

from autoreport_bot.config import AppConfig, ChannelConfig, SourceConfig
from autoreport_bot.connectors.base import DataRecord
from autoreport_bot.connectors.csv_connector import CsvConnector
from autoreport_bot.connectors.http_connector import HttpConnector
from autoreport_bot.connectors.json_connector import JsonConnector
from autoreport_bot.notifiers.base import BaseNotifier, DeliveryResult
from autoreport_bot.notifiers.discord import DiscordNotifier
from autoreport_bot.notifiers.dry_run import DryRunNotifier
from autoreport_bot.notifiers.slack import SlackNotifier
from autoreport_bot.renderers.markdown import render_markdown
from autoreport_bot.renderers.slack_blocks import render_slack_blocks
from autoreport_bot.summarizers.base import BaseSummarizer
from autoreport_bot.summarizers.extractive import ExtractiveSummarizer
from autoreport_bot.summarizers.llm_client import LLMClient

logger = logging.getLogger(__name__)


def build_connector(src: SourceConfig):
    """Instantiate the correct connector for a SourceConfig."""
    if src.type == "csv":
        return CsvConnector(name=src.name, path=src.path)
    if src.type == "json":
        return JsonConnector(name=src.name, path=src.path)
    if src.type == "http":
        return HttpConnector(name=src.name, url=src.url, headers=src.headers)
    raise ValueError(f"Unknown source type: {src.type!r}")


def build_notifier(ch: ChannelConfig, dry_run: bool) -> BaseNotifier:
    """Instantiate the correct notifier for a ChannelConfig."""
    if dry_run:
        return DryRunNotifier(channel_name=ch.name)
    if ch.type == "slack":
        return SlackNotifier(channel_name=ch.name, webhook_env=ch.webhook_env)
    if ch.type == "discord":
        return DiscordNotifier(channel_name=ch.name, webhook_env=ch.webhook_env)
    raise ValueError(f"Unknown channel type: {ch.type!r}")


def build_summarizer(config: AppConfig, dry_run: bool) -> BaseSummarizer:
    """Return the appropriate summarizer."""
    if dry_run:
        return ExtractiveSummarizer()
    return LLMClient(config=config.llm)


def run_pipeline(config: AppConfig, dry_run: bool = False) -> list[DeliveryResult]:
    """Execute the full fetch → summarize → deliver pipeline."""
    # 1. Fetch all records
    all_records: list[DataRecord] = []
    for src in config.sources:
        try:
            connector = build_connector(src)
            records = connector.fetch()
            logger.info("Fetched %d records from '%s'", len(records), src.name)
            all_records.extend(records)
        except Exception as exc:
            logger.warning("Failed to fetch from '%s': %s", src.name, exc)

    # 2. Summarize
    summarizer = build_summarizer(config, dry_run)
    summary = summarizer.summarize(all_records, title=config.report_title)

    # 3. Render
    blocks = render_slack_blocks(summary)
    markdown = render_markdown(summary)

    # 4. Deliver
    results: list[DeliveryResult] = []
    for ch in config.channels:
        notifier = build_notifier(ch, dry_run)
        result = notifier.deliver(blocks=blocks, markdown=markdown)
        if result.success:
            logger.info("Delivered to '%s'", ch.name)
        else:
            logger.warning("Delivery failed for '%s': %s", ch.name, result.message)
        results.append(result)

    return results
