# Roadmap

Sprint-based delivery. Each sprint has a Definition of Done (DoD); the order below is also the fallback priority if time runs short (parsing first, polish last).

| Sprint | Scope | Status |
|---|---|---|
| 0 | Foundation: package scaffold, data model, cache | ✅ done |
| 1 | Parsing FIT + GPX | ⏳ next |
| 2 | Segments | ⏳ |
| 3 | Analysis (best_efforts, check_compliance) | ⏳ |
| 4 | MCP server (wire the 9 tools) | ⏳ |
| 5 | Edge cases + polish | ⏳ |

## Sprint 0 — Foundation ✅

Repo scaffold, importable typed model, working cache.
- `src/models.py` — `Point`, `Lap`, `Segment`, `ActivityData` (data only).
- `src/cache.py` — `ActivityCache`, `(path, mtime)` keying with mtime invalidation.
- `tests/` — model + cache tests pass; parser tests skip until a fixture exists.

**DoD:** `from src.models import ActivityData` imports cleanly and the test suite is green.

## Sprint 1 — Parsing FIT + GPX

`parse_activity()` and `list_activities()` working on real files.
- `src/parser/fit.py` (`fitdecode`): `record` → `Point[]`, `lap` → `Lap[]`; optional fields degrade gracefully (indoor = no GPS, running = no power).
- `src/parser/gpx.py` (`gpxpy`): no native laps or power.
- Dispatch by extension in `src/parser/__init__.py`.
- Add an anonymised `tests/fixtures/sample.fit` (the two skipped parser tests then run).

**Gotchas:** FIT timestamps are seconds since 1989-12-31 (not Unix epoch); indoor files have no position fields; do not smooth GPX altitude here (that is `segments.py`'s job).

**DoD:** `parse_activity("tests/fixtures/sample.fit")` returns correct metadata.

## Sprint 2 — Segments

`get_laps`, `detect_segments`, `segment_by_time`, `segment_by_km`.
- Smooth altitude (30s rolling mean) **before** computing gradient.
- Group runs by type with a short continuity tolerance (a sub-threshold dip ≤ 10s does not cut).
- Discovery returns bounds; slice helpers aggregate a bounded range.

**Gotchas:** noisy GPS → smooth before, not after; `segment_by_km` interpolates between samples; no-GPS activity → `detect_segments` returns `[]`, `segment_by_km` returns an explicit error.

**DoD:** `detect_segments` surfaces climb/flat/descent on a ride with relief.

## Sprint 3 — Analysis

`best_efforts` and `check_compliance`.
- Sliding window with `numpy` (`sliding_window_view`); resample to 1 Hz, exclude paused time.
- `top_n` with the `min_gap_pct` non-overlap mask.
- `pace` computed on m/s, exposed as s/km.
- `check_compliance`: re-slice from bounds, count `pct_in_zone`, build a short `issue`, decide the verdict from `tolerance`.

**DoD:** `best_efforts` returns a coherent MMP curve for the sample file.

## Sprint 4 — MCP server

Expose the 9 tools via `FastMCP`, callable from Claude Code.
- Careful `@mcp.tool()` docstrings (the LLM reads them to choose tools).
- `main()` runs `mcp.run()` (stdio).
- Host config (`mcpServers`): `command: "uv"`, `args: ["run", "pace-trace"]`, `cwd: <repo>`.

**DoD:** Claude Code can call `parse_activity` + `get_laps` + `best_efforts` on a real FIT file.

## Sprint 5 — Edge cases + polish

Robustness on real-world inputs: indoor (no GPS), corrupt/truncated FIT, running with no power, TCX (mark unsupported), multi-file sequential calls. **DoD:** no crashes on these cases, with LLM-readable error messages.
