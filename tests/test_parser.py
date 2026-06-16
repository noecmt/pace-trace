"""Sprint 1 — parsing FIT/GPX into ActivityData. Skipped until a fixture exists."""

from __future__ import annotations

import pytest

from tests.conftest import SAMPLE_FIT, SAMPLE_GPX


@pytest.mark.skipif(not SAMPLE_FIT.exists(), reason="add tests/fixtures/sample.fit (Sprint 1)")
def test_parse_fit_metadata() -> None:
    from src.parser import parse

    activity = parse(str(SAMPLE_FIT))
    assert activity.duration_sec > 0
    assert activity.sport


@pytest.mark.skipif(not SAMPLE_GPX.exists(), reason="add tests/fixtures/sample.gpx (Sprint 1)")
def test_parse_gpx_metadata() -> None:
    from src.parser import parse

    activity = parse(str(SAMPLE_GPX))
    assert activity.has_gps
