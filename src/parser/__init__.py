"""Parser package — dispatches to the FIT or GPX parser by file extension.

Implemented in Sprint 1.
"""

from __future__ import annotations

import os

from src.models import ActivityData


def parse(file_path: str) -> ActivityData:
    """Parse an activity file into ``ActivityData``, dispatching by extension."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".fit":
        from src.parser.fit import parse_fit

        return parse_fit(file_path)
    if ext == ".gpx":
        from src.parser.gpx import parse_gpx

        return parse_gpx(file_path)
    raise ValueError(f"Unsupported activity file extension: {ext!r} (expected .fit or .gpx)")
