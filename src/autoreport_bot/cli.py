"""Command-line interface for autoreport-bot."""

from __future__ import annotations

import logging
import time

import click
import schedule as schedule_lib

from autoreport_bot.config import load_config
from autoreport_bot.pipeline import run_pipeline

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)


@click.group()
@click.version_option()
def main() -> None:
    """autoreport-bot — LLM-powered automated report delivery."""


@main.command()
@click.option(
    "--config",
    "-c",
    default="config.yaml",
    show_default=True,
    help="Path to YAML config file.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Print the report to stdout instead of posting. Works fully offline.",
)
def run(config: str, dry_run: bool) -> None:
    """Run the report pipeline once."""
    cfg = load_config(config)
    results = run_pipeline(cfg, dry_run=dry_run)
    failed = [r for r in results if not r.success]
    if failed:
        for r in failed:
            click.echo(f"[FAIL] {r.channel}: {r.message}", err=True)
        raise SystemExit(1)
    click.echo(f"Done. Delivered to {len(results)} channel(s).")


@main.command()
@click.option(
    "--config",
    "-c",
    default="config.yaml",
    show_default=True,
    help="Path to YAML config file.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Dry-run mode: print to stdout on every tick.",
)
def schedule(config: str, dry_run: bool) -> None:
    """Run the pipeline on a recurring schedule (cron-like)."""
    cfg = load_config(config)

    # Parse cron field "minute hour dom month dow" — use daily interval as approximation
    # For production, switch to APScheduler with cron trigger.
    cron_parts = cfg.schedule.cron.split()
    try:
        hour = int(cron_parts[1]) if cron_parts[1] != "*" else 9
        minute = int(cron_parts[0]) if cron_parts[0] != "*" else 0
    except (IndexError, ValueError):
        hour, minute = 9, 0

    run_time = f"{hour:02d}:{minute:02d}"
    click.echo(f"Scheduling daily report at {run_time} (config: {cfg.schedule.cron})")

    def job() -> None:
        logger.info("Running scheduled report...")
        run_pipeline(cfg, dry_run=dry_run)

    schedule_lib.every().day.at(run_time).do(job)

    while True:
        schedule_lib.run_pending()
        time.sleep(30)
