"""Report renderers (Slack Block Kit, plain Markdown)."""

from autoreport_bot.renderers.markdown import render_markdown
from autoreport_bot.renderers.slack_blocks import render_slack_blocks

__all__ = ["render_markdown", "render_slack_blocks"]
