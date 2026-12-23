"""Read station telemetry exported by the gateway."""
import csv
import math
from pathlib import Path

from .model import Reading, parse_timestamp


def read_station(path: Path, station: str) -> list[Reading]:
    readings = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source)
        expected = {"station", "timestamp", "temperature_c", "quality"}
        if not expected.issubset(rows.fieldnames or []):
            raise ValueError("telemetry is missing required columns")
        for line, row in enumerate(rows, start=2):
            if row["station"] != station:
                continue
            try:
                timestamp = parse_timestamp(row["timestamp"])
                quality = row["quality"].strip().lower()
                if quality not in {"good", "missing", "invalid"}:
                    raise ValueError("quality must be good, missing or invalid")
                value = float(row["temperature_c"]) if row["temperature_c"] else None
                if value is not None and not math.isfinite(value):
                    raise ValueError("temperature must be finite")
                if quality == "good" and value is None:
                    raise ValueError("good reading needs a temperature")
                readings.append(Reading(timestamp, value, quality))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"line {line}: {exc}") from exc
    readings.sort(key=lambda reading: reading.timestamp)
    if not readings:
        raise ValueError(f"no readings for station {station}")
    for left, right in zip(readings, readings[1:]):
        if left.timestamp == right.timestamp:
            raise ValueError(f"duplicate timestamp at station {station}")
    return readings
