"""Plain Markdown renderer."""

from __future__ import annotations

from datetime import UTC, datetime

from autoreport_bot.summarizers.base import SummaryResult


def render_markdown(summary: SummaryResult) -> str:
    """Return a plain Markdown string suitable for Discord or terminal output."""
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines: list[str] = [
        f"# {summary.title}",
        f"_Generated: {now}_",
        "",
        "## Highlights",
    ]
    for h in summary.highlights:
        lines.append(f"- {h}")

    if summary.action_items:
        lines += ["", "## Action Items"]
        for item in summary.action_items:
            lines.append(f"- [ ] {item}")

    return "\n".join(lines)
