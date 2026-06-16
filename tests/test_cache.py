"""Sprint 0 — the cache stores, retrieves, and invalidates on mtime change."""

from __future__ import annotations

import os
from pathlib import Path

from src.cache import ActivityCache
from src.models import ActivityData


def _activity_for(path: Path) -> ActivityData:
    from datetime import datetime

    return ActivityData(
        file_path=str(path), sport="cycling", start_time=datetime(2026, 6, 16, 9, 0, 0),
        duration_sec=3600, distance_m=30000, total_d_plus_m=400,
    )


def test_put_then_get_returns_data(tmp_path: Path) -> None:
    f = tmp_path / "ride.fit"
    f.write_bytes(b"fake")
    cache = ActivityCache()
    cache.put(str(f), _activity_for(f))
    assert cache.get(str(f)) is not None


def test_get_unknown_path_returns_none() -> None:
    assert ActivityCache().get("nope.fit") is None


def test_mtime_change_invalidates(tmp_path: Path) -> None:
    f = tmp_path / "ride.fit"
    f.write_bytes(b"fake")
    cache = ActivityCache()
    cache.put(str(f), _activity_for(f))

    # Bump mtime one hour into the future -> stale.
    future = os.path.getmtime(f) + 3600
    os.utime(f, (future, future))
    assert cache.get(str(f)) is None


def test_list_reports_entries(tmp_path: Path) -> None:
    f = tmp_path / "ride.fit"
    f.write_bytes(b"fake")
    cache = ActivityCache()
    cache.put(str(f), _activity_for(f))
    listed = cache.list()
    assert len(listed) == 1
    assert listed[0]["sport"] == "cycling"
    assert "cached_at" in listed[0]
