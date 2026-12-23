"""Aggregate temperature observations within a requested reporting window."""
from .model import Reading, Summary, Window


def summarize(readings: list[Reading], window: Window) -> Summary:
    weighted = covered = 0.0
    for i, reading in enumerate(readings):
        if not reading.usable:
            continue
        left = max(window.start, reading.timestamp)
        right = min(window.end, reading.timestamp + window.max_hold)
        if i + 1 < len(readings):
            right = min(right, readings[i + 1].timestamp)
        seconds = (right - left).total_seconds()
        if seconds <= 0:
            continue
        value = reading.temperature_c
        assert value is not None
        weighted += value * seconds
        covered += seconds

    coverage = covered / window.seconds
    if covered == 0 or coverage < window.min_coverage:
        return Summary(None, covered, coverage, "insufficient_coverage")
    return Summary(weighted / covered, covered, coverage, "ok")
