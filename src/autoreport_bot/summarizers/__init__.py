"""Summarization backends."""

from autoreport_bot.summarizers.base import BaseSummarizer, SummaryResult
from autoreport_bot.summarizers.extractive import ExtractiveSummarizer
from autoreport_bot.summarizers.llm_client import LLMClient

__all__ = ["BaseSummarizer", "SummaryResult", "ExtractiveSummarizer", "LLMClient"]
