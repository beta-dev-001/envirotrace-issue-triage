"""Shared telemetry and report contracts."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional


def parse_timestamp(value: str) -> datetime:
    """Require offset-aware ISO 8601 timestamps."""
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include an offset")
    return parsed


@dataclass(frozen=True)
class Reading:
    timestamp: datetime
    temperature_c: Optional[float]
    quality: str = "good"

    @property
    def usable(self) -> bool:
        return self.quality == "good" and self.temperature_c is not None


@dataclass(frozen=True)
class Window:
    start: datetime
    end: datetime
    max_hold: timedelta
    min_coverage: float = 0.8

    def __post_init__(self):
        if self.start.tzinfo is None or self.end.tzinfo is None:
            raise ValueError("window timestamps need an offset")
        if self.end <= self.start:
            raise ValueError("window end must be after start")
        if self.max_hold <= timedelta(0):
            raise ValueError("max_hold must be positive")
        if not 0 <= self.min_coverage <= 1:
            raise ValueError("min_coverage must be between 0 and 1")

    @property
    def seconds(self) -> float:
        return (self.end - self.start).total_seconds()


@dataclass(frozen=True)
class Summary:
    mean_c: Optional[float]
    covered_seconds: float
    coverage_ratio: float
    status: str
