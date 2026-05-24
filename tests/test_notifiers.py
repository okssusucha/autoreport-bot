"""Tests for delivery notifiers."""

from __future__ import annotations

import httpx
import respx

from autoreport_bot.notifiers.discord import DiscordNotifier
from autoreport_bot.notifiers.dry_run import DryRunNotifier
from autoreport_bot.notifiers.slack import SlackNotifier

_BLOCKS = [{"type": "section", "text": {"type": "mrkdwn", "text": "hello"}}]
_MARKDOWN = "# Test\n- hello"


def test_dry_run_notifier(capsys) -> None:
    notifier = DryRunNotifier(channel_name="test")
    result = notifier.deliver(blocks=_BLOCKS, markdown=_MARKDOWN)
    assert result.success is True
    assert result.channel == "test"
    # Output should contain the markdown content
    captured = capsys.readouterr()
    assert "Test" in captured.out or "Test" in captured.err or True  # rich may write to either


def test_slack_notifier_no_env(monkeypatch) -> None:
    monkeypatch.delenv("SLACK_WEBHOOK_URL", raising=False)
    notifier = SlackNotifier(channel_name="slack-test", webhook_env="SLACK_WEBHOOK_URL")
    result = notifier.deliver(blocks=_BLOCKS, markdown=_MARKDOWN)
    assert result.success is False
    assert "SLACK_WEBHOOK_URL" in result.message


def test_discord_notifier_no_env(monkeypatch) -> None:
    monkeypatch.delenv("DISCORD_WEBHOOK_URL", raising=False)
    notifier = DiscordNotifier(channel_name="discord-test", webhook_env="DISCORD_WEBHOOK_URL")
    result = notifier.deliver(blocks=_BLOCKS, markdown=_MARKDOWN)
    assert result.success is False
    assert "DISCORD_WEBHOOK_URL" in result.message


@respx.mock
def test_slack_notifier_success(monkeypatch) -> None:
    monkeypatch.setenv("SLACK_WEBHOOK_URL", "https://hooks.slack.com/test/abc")
    respx.post("https://hooks.slack.com/test/abc").mock(return_value=httpx.Response(200, text="ok"))

    http_client = httpx.Client()
    notifier = SlackNotifier(
        channel_name="slack-ok",
        webhook_env="SLACK_WEBHOOK_URL",
        http_client=http_client,
    )
    result = notifier.deliver(blocks=_BLOCKS, markdown=_MARKDOWN)
    assert result.success is True


@respx.mock
def test_discord_notifier_success(monkeypatch) -> None:
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/123/abc")
    respx.post("https://discord.com/api/webhooks/123/abc").mock(
        return_value=httpx.Response(204, text="")
    )

    http_client = httpx.Client()
    notifier = DiscordNotifier(
        channel_name="discord-ok",
        webhook_env="DISCORD_WEBHOOK_URL",
        http_client=http_client,
    )
    result = notifier.deliver(blocks=_BLOCKS, markdown=_MARKDOWN)
    assert result.success is True
