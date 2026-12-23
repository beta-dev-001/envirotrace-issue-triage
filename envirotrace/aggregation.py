"""Aggregate temperature observations within a requested reporting window."""
from .model import Reading, Summary, Window


def summarize(readings: list[Reading], window: Window) -> Summary:
    # Legacy logic: works only for regularly sampled, complete windows.
    samples = [
        reading.temperature_c
        for reading in readings
        if reading.usable and window.start <= reading.timestamp < window.end
    ]
    if not samples:
        return Summary(None, 0.0, 0.0, "insufficient_coverage")

    mean = sum(samples) / len(samples)
    return Summary(mean, window.seconds, 1.0, "ok")
