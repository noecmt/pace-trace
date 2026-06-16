"""Central data model — every module passes these types, never raw dicts.

Dicts appear only at the MCP boundary (tool return values), built from these types.
This module is pure data: dataclasses with light derived helpers, no parsing/analysis logic
(Sprint 0).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta


@dataclass
class Point:
    """One sample of the activity time series."""

    timestamp: datetime
    elapsed_sec: float          # seconds since activity start (paused time excluded upstream)
    distance_m: float           # cumulative distance from start
    lat: float | None = None
    lon: float | None = None
    altitude_m: float | None = None
    power_w: int | None = None
    heart_rate_bpm: int | None = None
    cadence_rpm: int | None = None
    speed_ms: float | None = None


@dataclass
class Lap:
    """A lap as recorded in the file (manual button press, auto-lap, or the session lap).

    Laps beat detected segments: if the file has them, the athlete already cut up the ride.
    The ``id`` is an internal sequential index for logging only — it is NOT part of the MCP
    contract, which addresses everything by time/km bounds (see CLAUDE.md, Contract #1).
    """

    id: int
    type: str                   # "manual" | "auto" | "session"
    start_time: datetime
    duration_sec: float
    distance_m: float
    avg_power_w: int | None = None
    max_power_w: int | None = None
    avg_hr_bpm: int | None = None
    avg_speed_ms: float | None = None
    points: list[Point] = field(default_factory=list)

    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(seconds=self.duration_sec)


@dataclass
class Segment:
    """A homogeneous stretch detected from the elevation/gradient profile.

    Like ``Lap``, ``id`` is internal only — the MCP exposes a segment by its time/km bounds.
    """

    id: int
    type: str                   # "climb" | "descent" | "flat"
    start_time: datetime
    duration_sec: float
    distance_m: float
    d_plus_m: float
    d_minus_m: float
    avg_gradient_pct: float | None = None
    avg_power_w: int | None = None
    avg_hr_bpm: int | None = None
    points: list[Point] = field(default_factory=list)

    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(seconds=self.duration_sec)


@dataclass
class ActivityData:
    """A fully parsed activity. The unit of caching, keyed by ``(path, mtime)``."""

    file_path: str
    sport: str                  # "cycling" | "running" | "swimming" | ...
    start_time: datetime
    duration_sec: float
    distance_m: float
    total_d_plus_m: float
    avg_power_w: int | None = None
    avg_hr_bpm: int | None = None
    points: list[Point] = field(default_factory=list)
    laps: list[Lap] = field(default_factory=list)   # empty if the file has no laps

    @property
    def has_gps(self) -> bool:
        """True if at least one point carries a GPS fix (False for indoor activities)."""
        return any(p.lat is not None and p.lon is not None for p in self.points)

    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(seconds=self.duration_sec)
