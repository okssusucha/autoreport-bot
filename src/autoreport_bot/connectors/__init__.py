"""Data source connectors."""

from autoreport_bot.connectors.base import BaseConnector, DataRecord
from autoreport_bot.connectors.csv_connector import CsvConnector
from autoreport_bot.connectors.http_connector import HttpConnector
from autoreport_bot.connectors.json_connector import JsonConnector

__all__ = [
    "BaseConnector",
    "DataRecord",
    "CsvConnector",
    "HttpConnector",
    "JsonConnector",
]
