"""Shared test fixtures and paths."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from src.models import ActivityData, Point

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLE_FIT = FIXTURES / "sample.fit"   # add a real anonymised file here for Sprint 1
SAMPLE_GPX = FIXTURES / "sample.gpx"


@pytest.fixture
def tiny_activity() -> ActivityData:
    """A minimal in-memory activity (no file) for model/cache unit tests."""
    start = datetime(2026, 6, 16, 9, 0, 0)
    points = [
        Point(timestamp=start, elapsed_sec=0.0, distance_m=0.0, power_w=200, speed_ms=8.0),
        Point(timestamp=start, elapsed_sec=1.0, distance_m=8.0, power_w=210, speed_ms=8.2),
    ]
    return ActivityData(
        file_path="<memory>",
        sport="cycling",
        start_time=start,
        duration_sec=1.0,
        distance_m=8.0,
        total_d_plus_m=0.0,
        avg_power_w=205,
        points=points,
    )
