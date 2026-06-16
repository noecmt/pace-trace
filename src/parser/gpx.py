"""GPX parsing with ``gpxpy``. Implemented in Sprint 1.

GPX has no native laps and no power (a Garmin extension may carry HR/cadence/power).
Altitude is often noisy — do NOT smooth it here; that is the job of analysis/segments.py.
"""

from __future__ import annotations

from src.models import ActivityData


def parse_gpx(file_path: str) -> ActivityData:
    raise NotImplementedError("Sprint 1")
