"""Configuration loading and validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class SourceConfig:
    name: str
    type: str  # "csv", "json", "http"
    path: str | None = None
    url: str | None = None
    headers: dict[str, str] = field(default_factory=dict)


@dataclass
class LLMConfig:
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o-mini"
    api_key_env: str = "OPENAI_API_KEY"
    prompt_template: str = (
        "Summarize the following data into a concise report with:\n"
        "- Key highlights (bullet points)\n"
        "- Action items (if any)\n\nData:\n{data}"
    )
    max_tokens: int = 800
    temperature: float = 0.3


@dataclass
class ChannelConfig:
    name: str
    type: str  # "slack" or "discord"
    webhook_env: str  # environment variable name holding the webhook URL


@dataclass
class ScheduleConfig:
    cron: str = "0 9 * * 1-5"  # weekdays at 9 AM
    timezone: str = "UTC"


@dataclass
class AppConfig:
    sources: list[SourceConfig]
    channels: list[ChannelConfig]
    llm: LLMConfig = field(default_factory=LLMConfig)
    schedule: ScheduleConfig = field(default_factory=ScheduleConfig)
    report_title: str = "Daily Digest"


def load_config(path: str | Path) -> AppConfig:
    """Load and parse YAML config file."""
    with open(path) as f:
        raw: dict[str, Any] = yaml.safe_load(f)

    sources = [SourceConfig(**s) for s in raw.get("sources", [])]
    channels = [ChannelConfig(**c) for c in raw.get("channels", [])]

    llm_raw = raw.get("llm", {})
    llm = LLMConfig(**llm_raw) if llm_raw else LLMConfig()

    sched_raw = raw.get("schedule", {})
    schedule = ScheduleConfig(**sched_raw) if sched_raw else ScheduleConfig()

    return AppConfig(
        sources=sources,
        channels=channels,
        llm=llm,
        schedule=schedule,
        report_title=raw.get("report_title", "Daily Digest"),
    )
