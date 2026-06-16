"""Segment detection and bound-based slicing. Implemented in Sprint 2.

Contract (see CLAUDE.md): time is the canonical axis. ``detect_segments`` returns each
segment's time bounds (and km bounds when GPS exists); the slice helpers take bounds back.
There are no segment IDs in the MCP contract.

Implementation notes for Sprint 2:
- Smooth altitude (30s rolling mean) BEFORE computing gradient, never after.
- Continuity tolerance: a sub-threshold gradient lasting <= 10s does not cut a run.
- Indoor (no GPS) -> detect_segments returns [], segment_by_km returns an explicit error.
"""

from __future__ import annotations

from src.models import ActivityData, Segment


def detect_segments(
    activity: ActivityData,
    min_climb_gradient_pct: float = 3.0,
    min_climb_duration_sec: float = 120.0,
    min_descent_gradient_pct: float = 2.0,
    min_descent_duration_sec: float = 60.0,
    min_flat_duration_sec: float = 300.0,
) -> list[Segment]:
    raise NotImplementedError("Sprint 2")


def slice_by_time(activity: ActivityData, time_start: float, time_end: float) -> Segment:
    """Slice by elapsed seconds (inclusive) and aggregate. Backs segment_by_time."""
    raise NotImplementedError("Sprint 2")


def slice_by_km(activity: ActivityData, km_start: float, km_end: float) -> Segment:
    """Slice by cumulative distance (inclusive), interpolating bounds. Backs segment_by_km."""
    raise NotImplementedError("Sprint 2")
