"""Extractive (offline) summarizer — no LLM required.

Produces a readable digest by sampling records and formatting field values.
Used as the dry-run / offline fallback.
"""

from __future__ import annotations

from autoreport_bot.connectors.base import DataRecord
from autoreport_bot.summarizers.base import BaseSummarizer, SummaryResult

_MAX_RECORDS_SHOWN = 10
_MAX_VALUE_LEN = 120


class ExtractiveSummarizer(BaseSummarizer):
    """Builds a highlights list directly from the raw data without calling an LLM."""

    def summarize(self, records: list[DataRecord], title: str) -> SummaryResult:
        highlights: list[str] = []
        action_items: list[str] = []
        sources_seen: set[str] = set()

        for rec in records[:_MAX_RECORDS_SHOWN]:
            sources_seen.add(rec.source)
            parts = []
            for k, v in rec.data.items():
                val = str(v).strip()
                if not val or val.lower() in ("none", "null", ""):
                    continue
                if len(val) > _MAX_VALUE_LEN:
                    val = val[:_MAX_VALUE_LEN] + "…"
                parts.append(f"{k}: {val}")
            if parts:
                highlights.append(" | ".join(parts))

            # Heuristic: rows with "action", "todo", "task" key become action items
            for k, v in rec.data.items():
                if any(kw in k.lower() for kw in ("action", "todo", "task", "next")):
                    action_items.append(f"[{rec.source}] {v}")

        if len(records) > _MAX_RECORDS_SHOWN:
            highlights.append(f"… and {len(records) - _MAX_RECORDS_SHOWN} more records")

        raw = "\n".join(highlights)
        return SummaryResult(
            title=title,
            highlights=highlights or ["No records to display."],
            action_items=action_items,
            raw_text=raw,
        )
