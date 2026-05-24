"""Tests for Slack Block Kit and Markdown renderers."""

from __future__ import annotations

from autoreport_bot.renderers.markdown import render_markdown
from autoreport_bot.renderers.slack_blocks import render_slack_blocks
from autoreport_bot.summarizers.base import SummaryResult


def _sample_summary() -> SummaryResult:
    return SummaryResult(
        title="Daily Digest",
        highlights=["Deployed v1.2", "Closed 5 tickets"],
        action_items=["Review PR #10"],
    )


def test_render_markdown_contains_title() -> None:
    md = render_markdown(_sample_summary())
    assert "# Daily Digest" in md


def test_render_markdown_contains_highlights() -> None:
    md = render_markdown(_sample_summary())
    assert "- Deployed v1.2" in md
    assert "- Closed 5 tickets" in md


def test_render_markdown_contains_action_items() -> None:
    md = render_markdown(_sample_summary())
    assert "- [ ] Review PR #10" in md


def test_render_markdown_no_action_items() -> None:
    summary = SummaryResult(title="Empty", highlights=["Nothing to report"], action_items=[])
    md = render_markdown(summary)
    assert "Action Items" not in md


def test_slack_blocks_header() -> None:
    blocks = render_slack_blocks(_sample_summary())
    header = next(b for b in blocks if b.get("type") == "header")
    assert header["text"]["text"] == "Daily Digest"


def test_slack_blocks_highlights() -> None:
    blocks = render_slack_blocks(_sample_summary())
    section_texts = [
        b["text"]["text"]
        for b in blocks
        if b.get("type") == "section" and "text" in b
    ]
    assert any("Deployed v1.2" in t for t in section_texts)


def test_slack_blocks_action_items() -> None:
    blocks = render_slack_blocks(_sample_summary())
    section_texts = [
        b["text"]["text"]
        for b in blocks
        if b.get("type") == "section" and "text" in b
    ]
    assert any("Review PR #10" in t for t in section_texts)


def test_slack_blocks_no_action_items_no_extra_divider() -> None:
    summary = SummaryResult(title="Clean", highlights=["ok"], action_items=[])
    blocks = render_slack_blocks(summary)
    # Only one divider (after context) when no action items
    dividers = [b for b in blocks if b.get("type") == "divider"]
    assert len(dividers) == 1
