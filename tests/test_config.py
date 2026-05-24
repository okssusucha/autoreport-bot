"""Tests for configuration loading."""

from __future__ import annotations

from pathlib import Path

from autoreport_bot.config import load_config

_SAMPLE_YAML = """\
report_title: "KPI Report"

sources:
  - name: sales-csv
    type: csv
    path: examples/sample_data.csv
  - name: metrics-api
    type: http
    url: https://example.com/metrics

channels:
  - name: slack-daily
    type: slack
    webhook_env: SLACK_WEBHOOK_URL
  - name: discord-ops
    type: discord
    webhook_env: DISCORD_WEBHOOK_URL

llm:
  model: gpt-4o-mini
  max_tokens: 600

schedule:
  cron: "0 9 * * 1-5"
"""


def test_load_config_basic(tmp_path: Path) -> None:
    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text(_SAMPLE_YAML)
    cfg = load_config(cfg_file)

    assert cfg.report_title == "KPI Report"
    assert len(cfg.sources) == 2
    assert cfg.sources[0].name == "sales-csv"
    assert cfg.sources[0].type == "csv"
    assert cfg.sources[1].url == "https://example.com/metrics"
    assert len(cfg.channels) == 2
    assert cfg.channels[0].type == "slack"
    assert cfg.llm.model == "gpt-4o-mini"
    assert cfg.llm.max_tokens == 600
    assert cfg.schedule.cron == "0 9 * * 1-5"


def test_load_config_defaults(tmp_path: Path) -> None:
    minimal = "sources: []\nchannels: []\n"
    cfg_file = tmp_path / "minimal.yaml"
    cfg_file.write_text(minimal)
    cfg = load_config(cfg_file)

    assert cfg.report_title == "Daily Digest"
    assert cfg.llm.model == "gpt-4o-mini"
    assert cfg.schedule.cron == "0 9 * * 1-5"
