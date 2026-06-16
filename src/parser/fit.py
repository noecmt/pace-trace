"""FIT parsing with ``fitdecode`` (Garmin binary format). Implemented in Sprint 1.

Gotchas to handle there:
- FIT timestamps are seconds since 1989-12-31, not the Unix epoch.
- Indoor activities have no position_lat/position_long -> lat/lon stay None.
- Running activities usually have no power -> power_w stays None.
"""

from __future__ import annotations

from src.models import ActivityData


def parse_fit(file_path: str) -> ActivityData:
    raise NotImplementedError("Sprint 1")
