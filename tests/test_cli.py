"""Tests for the CLI — focus on --dry-run working fully offline."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from autoreport_bot.cli import main

_CONFIG_YAML = """\
report_title: "CLI Test Report"

sources:
  - name: test-json
    type: json
    path: {json_path}

channels:
  - name: slack-test
    type: slack
    webhook_env: SLACK_WEBHOOK_URL
"""

_DATA_JSON = [
    {"task": "Deploy backend", "status": "done", "owner": "Alice"},
    {"task": "Write tests", "status": "in-progress", "owner": "Bob"},
]


def test_dry_run_offline(tmp_path: Path) -> None:
    """--dry-run must work fully offline with no API keys or webhooks."""
    json_file = tmp_path / "data.json"
    json_file.write_text(json.dumps(_DATA_JSON))

    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text(_CONFIG_YAML.format(json_path=str(json_file)))

    runner = CliRunner()
    result = runner.invoke(main, ["run", "--config", str(cfg_file), "--dry-run"])

    assert result.exit_code == 0, f"CLI exited {result.exit_code}:\n{result.output}"
    # Rendered output should contain the report title or 'Done'
    assert "CLI Test Report" in result.output or "Done" in result.output


def test_run_no_webhook_fails(tmp_path: Path, monkeypatch) -> None:
    """Without --dry-run and no webhook set, delivery should fail gracefully."""
    monkeypatch.delenv("SLACK_WEBHOOK_URL", raising=False)

    json_file = tmp_path / "data.json"
    json_file.write_text(json.dumps(_DATA_JSON))

    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text(_CONFIG_YAML.format(json_path=str(json_file)))

    runner = CliRunner()
    result = runner.invoke(main, ["run", "--config", str(cfg_file)])
    # Should exit non-zero because webhook is missing
    assert result.exit_code != 0


def test_version() -> None:
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output
