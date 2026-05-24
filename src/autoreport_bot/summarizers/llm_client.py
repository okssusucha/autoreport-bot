"""LLM-backed summarizer using an OpenAI-compatible API."""

from __future__ import annotations

import json
import os
import textwrap

import httpx

from autoreport_bot.config import LLMConfig
from autoreport_bot.connectors.base import DataRecord
from autoreport_bot.summarizers.base import BaseSummarizer, SummaryResult
from autoreport_bot.summarizers.extractive import ExtractiveSummarizer

_SYSTEM_PROMPT = textwrap.dedent("""\
    You are a concise business report writer.
    Given raw data records, produce a JSON object with exactly these keys:
    {
      "highlights": ["string", ...],   // 3-7 bullet-point highlights
      "action_items": ["string", ...]  // 0-5 concrete action items (empty list if none)
    }
    Be factual. Do not invent data. Output ONLY valid JSON.
""")


class LLMClient(BaseSummarizer):
    """Calls an OpenAI-compatible chat/completions endpoint to summarize data."""

    def __init__(self, config: LLMConfig, http_client: httpx.Client | None = None) -> None:
        self.config = config
        self._http = http_client  # injectable for testing
        self._fallback = ExtractiveSummarizer()

    def _get_api_key(self) -> str | None:
        return os.environ.get(self.config.api_key_env)

    def summarize(self, records: list[DataRecord], title: str) -> SummaryResult:
        api_key = self._get_api_key()
        if not api_key:
            # Fall back to extractive summary when no key is present
            return self._fallback.summarize(records, title)

        # Serialize records to a compact text block for the prompt
        data_text = self._records_to_text(records)
        user_prompt = self.config.prompt_template.format(data=data_text)

        payload = {
            "model": self.config.model,
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "response_format": {"type": "json_object"},
        }

        client = self._http or httpx.Client(timeout=30.0)
        try:
            resp = client.post(
                f"{self.config.base_url.rstrip('/')}/chat/completions",
                json=payload,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            highlights = parsed.get("highlights", [])
            action_items = parsed.get("action_items", [])
            raw_text = "\n".join(highlights)
            return SummaryResult(
                title=title,
                highlights=highlights,
                action_items=action_items,
                raw_text=raw_text,
            )
        except Exception:
            # Any LLM error falls back to extractive
            return self._fallback.summarize(records, title)

    @staticmethod
    def _records_to_text(records: list[DataRecord]) -> str:
        lines: list[str] = []
        for i, rec in enumerate(records[:50], 1):
            kv = ", ".join(f"{k}={v}" for k, v in rec.data.items())
            lines.append(f"{i}. [{rec.source}] {kv}")
        if len(records) > 50:
            lines.append(f"(... {len(records) - 50} more records)")
        return "\n".join(lines)
