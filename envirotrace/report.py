"""Scenario loading and machine-readable report generation."""
import json
from dataclasses import asdict
from datetime import timedelta
from pathlib import Path

from .aggregation import summarize
from .ingest import read_station
from .model import Window, parse_timestamp


def run_scenario(config_path: Path) -> dict:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    window = Window(
        start=parse_timestamp(config["start"]),
        end=parse_timestamp(config["end"]),
        max_hold=timedelta(minutes=config["max_hold_minutes"]),
        min_coverage=config["min_coverage"],
    )
    source = config_path.parent / config["input"]
    readings = read_station(source, config["station"])
    summary = summarize(readings, window)
    return {
        "station": config["station"],
        "window_start": config["start"],
        "window_end": config["end"],
        "max_hold_minutes": config["max_hold_minutes"],
        "min_coverage": config["min_coverage"],
        **asdict(summary),
    }
