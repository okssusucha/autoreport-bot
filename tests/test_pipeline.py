"""Integration-style tests for the pipeline."""

from __future__ import annotations

import json
from pathlib import Path

from autoreport_bot.config import AppConfig, ChannelConfig, LLMConfig, ScheduleConfig, SourceConfig
from autoreport_bot.pipeline import run_pipeline


def _make_config(json_path: str) -> AppConfig:
    return AppConfig(
        report_title="Pipeline Test",
        sources=[SourceConfig(name="test-src", type="json", path=json_path)],
        channels=[ChannelConfig(name="stdout", type="slack", webhook_env="SLACK_WEBHOOK_URL")],
        llm=LLMConfig(),
        schedule=ScheduleConfig(),
    )


def test_pipeline_dry_run(tmp_path: Path) -> None:
    data = [{"item": "task A", "priority": "high"}, {"item": "task B", "priority": "low"}]
    json_file = tmp_path / "data.json"
    json_file.write_text(json.dumps(data))

    cfg = _make_config(str(json_file))
    results = run_pipeline(cfg, dry_run=True)

    assert len(results) == 1
    assert results[0].success is True
    assert results[0].message == "dry-run ok"


def test_pipeline_empty_sources(tmp_path: Path) -> None:
    json_file = tmp_path / "empty.json"
    json_file.write_text("[]")
    cfg = _make_config(str(json_file))
    results = run_pipeline(cfg, dry_run=True)
    assert results[0].success is True
