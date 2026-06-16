"""Sprint 0 — the data model is importable and the derived helpers behave."""

from __future__ import annotations

from datetime import datetime, timedelta

from src.models import ActivityData, Lap, Point, Segment


def test_activitydata_importable_and_constructs(tiny_activity: ActivityData) -> None:
    assert tiny_activity.sport == "cycling"
    assert len(tiny_activity.points) == 2


def test_end_time_derives_from_duration() -> None:
    start = datetime(2026, 6, 16, 9, 0, 0)
    lap = Lap(id=1, type="manual", start_time=start, duration_sec=300, distance_m=2000)
    assert lap.end_time == start + timedelta(seconds=300)

    seg = Segment(
        id=1, type="climb", start_time=start, duration_sec=600,
        distance_m=2500, d_plus_m=150, d_minus_m=0,
    )
    assert seg.end_time == start + timedelta(seconds=600)


def test_has_gps_false_without_coordinates(tiny_activity: ActivityData) -> None:
    assert tiny_activity.has_gps is False


def test_has_gps_true_with_coordinates() -> None:
    start = datetime(2026, 6, 16, 9, 0, 0)
    activity = ActivityData(
        file_path="<memory>", sport="cycling", start_time=start,
        duration_sec=1.0, distance_m=0.0, total_d_plus_m=0.0,
        points=[Point(timestamp=start, elapsed_sec=0.0, distance_m=0.0, lat=45.1, lon=5.7)],
    )
    assert activity.has_gps is True
