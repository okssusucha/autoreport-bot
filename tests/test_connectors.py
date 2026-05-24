"""Tests for data source connectors."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import respx

from autoreport_bot.connectors.csv_connector import CsvConnector
from autoreport_bot.connectors.http_connector import HttpConnector
from autoreport_bot.connectors.json_connector import JsonConnector


def test_csv_connector(tmp_path: Path) -> None:
    csv_file = tmp_path / "data.csv"
    csv_file.write_text("name,status\nAlice,done\nBob,pending\n")
    connector = CsvConnector(name="test-csv", path=csv_file)
    records = connector.fetch()
    assert len(records) == 2
    assert records[0].source == "test-csv"
    assert records[0].data["name"] == "Alice"
    assert records[1].data["status"] == "pending"


def test_json_connector_list(tmp_path: Path) -> None:
    json_file = tmp_path / "data.json"
    json_file.write_text(json.dumps([{"id": 1, "msg": "hello"}, {"id": 2, "msg": "world"}]))
    connector = JsonConnector(name="test-json", path=json_file)
    records = connector.fetch()
    assert len(records) == 2
    assert records[0].data["msg"] == "hello"


def test_json_connector_dict(tmp_path: Path) -> None:
    json_file = tmp_path / "single.json"
    json_file.write_text(json.dumps({"key": "value"}))
    connector = JsonConnector(name="test-json-dict", path=json_file)
    records = connector.fetch()
    assert len(records) == 1
    assert records[0].data["key"] == "value"


@respx.mock
def test_http_connector_list() -> None:
    url = "https://example.com/api/data"
    payload = [{"id": 1, "title": "Issue A"}, {"id": 2, "title": "Issue B"}]
    respx.get(url).mock(return_value=httpx.Response(200, json=payload))

    connector = HttpConnector(name="test-http", url=url)
    records = connector.fetch()
    assert len(records) == 2
    assert records[0].data["title"] == "Issue A"


@respx.mock
def test_http_connector_envelope() -> None:
    url = "https://example.com/api/items"
    payload = {"total": 2, "data": [{"val": "x"}, {"val": "y"}]}
    respx.get(url).mock(return_value=httpx.Response(200, json=payload))

    connector = HttpConnector(name="test-http-env", url=url)
    records = connector.fetch()
    assert len(records) == 2
    assert records[1].data["val"] == "y"
