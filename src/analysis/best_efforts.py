"""Mean-maximal-power/pace curve via sliding window. Implemented in Sprint 3.

Implementation notes for Sprint 3:
- Resample to 1 Hz and exclude paused time before sliding (CLAUDE.md, Contract #6).
- Use numpy sliding_window_view; 1s step for duration windows.
- top_n with min_gap_pct: after a best, mask gap = window * min_gap_pct seconds.
- metric="pace": compute on m/s (best mean = highest speed), expose as s/km.
- Missing metric (e.g. no power on a run) -> return null, never raise.
"""

from __future__ import annotations

from src.models import ActivityData

DEFAULT_DURATION_WINDOWS = ["5s", "30s", "1min", "5min", "10min", "20min", "1h"]
DEFAULT_DISTANCE_WINDOWS = ["500m", "1km", "5km", "10km"]


def best_efforts(
    activity: ActivityData,
    metric: str = "power",
    top_n: int = 3,
    min_gap_pct: float = 0.5,
    duration_windows: list[str] | None = None,
    distance_windows: list[str] | None = None,
) -> dict:
    raise NotImplementedError("Sprint 3")
