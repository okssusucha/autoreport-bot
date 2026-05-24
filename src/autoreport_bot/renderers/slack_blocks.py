"""Slack Block Kit renderer."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from autoreport_bot.summarizers.base import SummaryResult


def render_slack_blocks(summary: SummaryResult) -> list[dict[str, Any]]:
    """Return a Slack Block Kit blocks list for the given summary."""
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")

    blocks: list[dict[str, Any]] = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": summary.title, "emoji": True},
        },
        {
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": f"Generated: {now}"}],
        },
        {"type": "divider"},
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": "*Highlights*"},
        },
    ]

    # Each highlight as its own section (Slack limits ~3000 chars per block)
    for h in summary.highlights:
        blocks.append(
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"• {h}"},
            }
        )

    if summary.action_items:
        blocks.append({"type": "divider"})
        blocks.append(
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": "*Action Items*"},
            }
        )
        action_text = "\n".join(f"☐ {a}" for a in summary.action_items)
        blocks.append(
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": action_text},
            }
        )

    return blocks
