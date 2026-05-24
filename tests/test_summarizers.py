"""Tests for summarization backends."""

from __future__ import annotations

import json

import httpx
import respx

from autoreport_bot.config import LLMConfig
from autoreport_bot.connectors.base import DataRecord
from autoreport_bot.summarizers.extractive import ExtractiveSummarizer
from autoreport_bot.summarizers.llm_client import LLMClient


def _make_records(n: int = 3) -> list[DataRecord]:
    return [DataRecord(source="test", data={"id": i, "msg": f"item {i}"}) for i in range(n)]


def test_extractive_summarizer_basic() -> None:
    summarizer = ExtractiveSummarizer()
    records = _make_records(3)
    result = summarizer.summarize(records, title="Test Report")
    assert result.title == "Test Report"
    assert len(result.highlights) == 3
    assert "id: 0" in result.highlights[0]


def test_extractive_summarizer_empty() -> None:
    summarizer = ExtractiveSummarizer()
    result = summarizer.summarize([], title="Empty")
    assert result.highlights == ["No records to display."]


def test_extractive_summarizer_truncation() -> None:
    summarizer = ExtractiveSummarizer()
    records = _make_records(15)
    result = summarizer.summarize(records, title="Big")
    # Should cap at _MAX_RECORDS_SHOWN (10) + trailing ellipsis note
    assert any("more records" in h for h in result.highlights)


def test_llm_client_falls_back_without_key(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    cfg = LLMConfig(api_key_env="OPENAI_API_KEY")
    client = LLMClient(config=cfg)
    records = _make_records(2)
    result = client.summarize(records, title="Fallback Test")
    # Should fall back to extractive — highlights should be non-empty
    assert result.title == "Fallback Test"
    assert len(result.highlights) >= 1


@respx.mock
def test_llm_client_calls_api(monkeypatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key-123")
    cfg = LLMConfig(
        base_url="https://api.openai.com/v1",
        model="gpt-4o-mini",
        api_key_env="OPENAI_API_KEY",
    )
    llm_response = {
        "choices": [
            {
                "message": {
                    "content": json.dumps(
                        {
                            "highlights": ["All systems nominal", "3 tasks completed"],
                            "action_items": ["Review PR #42"],
                        }
                    )
                }
            }
        ]
    }
    respx.post("https://api.openai.com/v1/chat/completions").mock(
        return_value=httpx.Response(200, json=llm_response)
    )

    http_client = httpx.Client()
    client = LLMClient(config=cfg, http_client=http_client)
    records = _make_records(2)
    result = client.summarize(records, title="LLM Test")
    assert "All systems nominal" in result.highlights
    assert "Review PR #42" in result.action_items
