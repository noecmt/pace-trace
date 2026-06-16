"""In-memory activity cache keyed by ``(path, mtime)``.

The MCP server is stateless across calls; this cache is the one piece of process-local state,
and it is purely an optimisation: an unchanged file is never re-parsed. If the file's mtime
changes, the stale entry is dropped on the next ``get`` and the caller re-parses.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime

from src.models import ActivityData


@dataclass
class CacheEntry:
    data: ActivityData
    mtime: float
    cached_at: datetime


class ActivityCache:
    """Maps an absolute file path to its parsed ``ActivityData``, invalidated by mtime."""

    def __init__(self) -> None:
        self._entries: dict[str, CacheEntry] = {}

    @staticmethod
    def _key(path: str) -> str:
        return os.path.abspath(path)

    def get(self, path: str) -> ActivityData | None:
        """Return cached data if present and still fresh; otherwise None (drops stale entry)."""
        key = self._key(path)
        entry = self._entries.get(key)
        if entry is None:
            return None
        try:
            current_mtime = os.path.getmtime(key)
        except OSError:
            # File vanished or unreadable — forget it.
            self._entries.pop(key, None)
            return None
        if current_mtime != entry.mtime:
            self._entries.pop(key, None)
            return None
        return entry.data

    def put(self, path: str, data: ActivityData) -> None:
        """Cache ``data`` for ``path`` at the file's current mtime."""
        key = self._key(path)
        self._entries[key] = CacheEntry(
            data=data,
            mtime=os.path.getmtime(key),
            cached_at=datetime.now(),
        )

    def list(self) -> list[dict]:
        """Compact view of cached entries — backs the ``list_cached`` debug tool."""
        return [
            {
                "file_path": key,
                "cached_at": entry.cached_at.isoformat(timespec="seconds"),
                "sport": entry.data.sport,
                "duration_sec": entry.data.duration_sec,
            }
            for key, entry in self._entries.items()
        ]

    def clear(self) -> None:
        self._entries.clear()
