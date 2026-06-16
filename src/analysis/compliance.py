"""Zone-compliance verdict over a bounded slice. Implemented in Sprint 3.

Intentionally dumb: it does NOT know PACE zones. The caller (LLM) passes concrete bounds.
Takes time/km bounds and re-slices internally — raw points never round-trip through the LLM
(CLAUDE.md, Contract #3).

tolerance widens the zone by that fraction on each side before counting pct_in_zone.
verdict thresholds on pct_in_zone: met >= 0.90, partial >= 0.60, else failed.
"""

from __future__ import annotations

from src.models import ActivityData


def check_compliance(
    activity: ActivityData,
    metric: str,                 # "power" | "hr" | "pace"
    zone_min: float,
    zone_max: float,
    time_start: float | None = None,
    time_end: float | None = None,
    km_start: float | None = None,
    km_end: float | None = None,
    tolerance: float = 0.05,
) -> dict:
    raise NotImplementedError("Sprint 3")
