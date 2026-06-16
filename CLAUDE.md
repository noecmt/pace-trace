# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

**pace-trace** is a Python **MCP server** that analyses local activity files (FIT / GPX) at **segment granularity** and returns compact, coaching-oriented summaries to a host LLM. It is the missing link between "I have the raw streams" and "I can coach this": the Strava MCP returns a whole activity in bulk (thousands of raw rows the LLM cannot reason over), pace-trace slices it into climbs/descents/flats/laps, computes a power/pace curve, and issues a zone-compliance verdict.

It is a **standalone tool** — usable on its own, or plugged into the PACE agent (sibling repo `../pace-method`) via host MCP config. It has **no knowledge of the PACE method**: it does not read `zones.json`, does not know what "Z4" means. The LLM is the bridge — it reads the prescription/zones on the PACE side and passes concrete bounds (e.g. `280, 320` watts) into pace-trace's dumb, decoupled functions. Keep that boundary intact: **never import PACE concepts into this repo.**

Docs and code comments are written in **English** (to stay homogeneous with `pace-method`).

## Current state

**Sprint 0 complete.** The package scaffold, the typed data model, and the cache exist and are tested; parsing/analysis/MCP modules are documented stubs raising `NotImplementedError`.

Read the design docs before touching anything — they are the source of truth:

- `docs/architecture.md` — design principles (stateless+cache, two-pass pattern, the data model, decoupling from PACE) and a typical coaching flow.
- `docs/api.md` — the 9-tool reference: signatures, params, return shapes, bounds addressing, units, verdict thresholds.
- `docs/roadmap.md` — Sprints 0→5 and current status.
- `docs/internals/` — **private** working notes (French brainstorm / sprint plan), gitignored; not authoritative and may lag the docs above.

What exists now:
- `src/models.py` — `Point`, `Lap`, `Segment`, `ActivityData` (data only, no logic).
- `src/cache.py` — `ActivityCache`, keyed by `(path, mtime)` with mtime invalidation.
- `src/{server,parser,analysis}` — stubs marking where each sprint plugs in.
- `tests/` — real tests for models + cache; `test_parser.py` skips until a fixture exists.

Follow the sprint order next: Sprint 1 parsing → Sprint 2 segments → Sprint 3 analysis → Sprint 4 MCP server → Sprint 5 edge cases. See `docs/roadmap.md` for the fallback priority.

## Core architecture (the parts that span files)

**Stateless server + internal cache.** The server keeps no session. Every tool takes a `file_path`. The parser caches by `(path, mtime)` → `ActivityData`; an unchanged file is never re-parsed. The LLM never sends bytes — only a path. (In a future `pace-chat` UI the file is uploaded to a temp dir and the path is passed; same API.)

**Two-pass pattern — the LLM never sees raw streams.** `detect_segments` / `get_laps` return ~30-token summaries that include each item's bounds; the LLM picks the relevant ranges by coaching context, then drills down with `segment_by_time` / `segment_by_km` / `check_compliance`. `detect_segments` is called **once per flow** — the LLM keeps the list in context and reuses the bounds. **Laps beat detected segments**: if the file has manual laps, `get_laps()` is enough — the athlete already cut up the ride.

**Typed data model, no loose dicts between modules.** Everything flows through the dataclasses in `models.py` (`Point`, `Lap`, `Segment`, `ActivityData`). Dicts appear only at the MCP boundary (tool return values), built from those types.

## Contract decisions (resolved — implement these, they patch gaps in the design docs)

The sprint plan's signatures have a few under-specified spots. These are now fixed; the design docs predate them, so **this section wins on conflict**:

1. **Addressing is by bounds, never by segment IDs. The server is fully stateless, even for drill-down.** Discovery tools (`detect_segments`, `get_laps`) **return the bounds** of each segment/lap; drill-down tools take those bounds back. There are **no segment IDs**, no "last segmentation" stored server-side, no namespace. A bound is self-contained, so re-running `detect_segments` with different thresholds has zero side effects. This kills the two ID-identity gaps the original 10-signature design had. Consequence: **`stats(segment_id)` is removed** — it was just "full detail of a chosen segment", which is exactly `segment_by_time(its bounds)`. The surface is **9 tools**, not 10.

2. **Time is the canonical axis; km is a bonus.** Every activity has reliable elapsed time; distance/GPS can be missing (indoor) or noisy. So discovery tools **always** return time bounds (`start_time`/`end_time`) and return km bounds **only when GPS exists**. The LLM passes back whichever axis the user spoke in ("that climb" → the segment's time bounds; "from km 10 to 15" → km). Bounds are returned at **whole-second precision** and slices are **inclusive** (`start <= t <= end`); a re-rounded bound shifts the slice by at most one sample — acceptable, just document it.

3. **`check_compliance` takes bounds and re-slices internally — raw points NEVER round-trip through the LLM.** It accepts `time_start/time_end` (or `km_start/km_end`), re-derives the points from the cache, and computes `pct_in_zone` there. Do **not** add a parameter carrying raw samples.

4. **Pace units.** Human-facing pace (inputs `zone_min`/`zone_max` for `metric="pace"`, and any pace output) is in **s/km**. Internally compute on **m/s** for the sliding window (best mean = highest speed, not lowest time), convert at the boundary.

5. **`tolerance` semantics in `check_compliance`.** `tolerance` widens the zone bounds by that fraction on each side before counting `pct_in_zone` (e.g. `0.05` → `[zone_min×0.95, zone_max×1.05]`). The `verdict` thresholds on `pct_in_zone`: `met` ≥ 0.90, `partial` ≥ 0.60, else `failed`. Document the exact cutoffs on the tool docstring.

6. **Resample to 1 Hz before windowed analysis; exclude paused time.** FIT files have pauses / irregular sampling; `best_efforts`'s "1s step" assumes a regular grid. Resample so a window of N seconds = N samples, and **drop paused time** (standard power-curve convention) rather than zero-filling it — a stop at a red light must not dilute a best effort. Document the choice on the tool docstring.

7. **`list_activities` reads cheap metadata only.** Do not full-parse every file to list a folder. Read the minimal header (FIT `file_id` / first record timestamp, GPX first trackpoint) for `date`/`sport`/`distance`/`duration`.

8. **`list_cached` is debug-only.** Keep it, but its docstring must say *"debug/introspection only — do not call during a coaching flow"* so the LLM does not invoke it spuriously.

## The 9 MCP tools

`parse_activity` · `list_activities` · `get_laps` · `detect_segments` · `segment_by_km` · `segment_by_time` · `check_compliance` · `best_efforts` · `list_cached`.

(`stats` from the original 10 is removed — see Contract decision #1. Discovery tools return bounds; `segment_by_time`/`segment_by_km` return the full detail.)

Full signatures live in `docs/api.md`. The `@mcp.tool()` **docstrings are load-bearing**: they are what the LLM reads to decide which tool to call and with what bounds. Write them as carefully as the code.

## Rules you must not break

- **The LLM never receives raw point streams.** Every tool returns compact aggregates. `detect_segments` returns summaries; drill-down returns scalars. If a return value would contain thousands of samples, the design is wrong.
- **No PACE coupling.** pace-trace knows zones only as `zone_min`/`zone_max` numbers passed in. No reading of `zones.json`, no method awareness. The decoupling is the whole point.
- **`best_efforts` and `check_compliance` are deterministic.** Never let the LLM do the arithmetic — these compute exact ground truth the LLM then interprets.
- **Missing metrics return `null`, never an exception.** Running activity with no power → `best_efforts(metric="power")` returns `null`. Indoor with no GPS → `detect_segments` returns `[]` and `segment_by_km` returns an explicit error, not a crash.
- **Smooth altitude before computing gradient, never after.** GPS altitude is noisy; a raw point-to-point gradient is garbage. (30s rolling mean per the plan.)
- **Never run git commands yourself.** Do not `git init`, commit, branch, push, or stage anything. When a git action is needed, **print the exact command(s) for the user to run** and stop there. The user drives git.
- **Never hard-wrap prose in files.** Keep each paragraph and each list item on a single line; separate blocks with blank lines only. Do not insert mid-sentence line breaks in Markdown.

## Stack & layout

- **Python ≥ 3.11**, package manager **uv** (`uv sync`, `uv run pace-trace`).
- Deps: `fitdecode` (FIT), `gpxpy` (GPX), `mcp[cli]` (FastMCP), `numpy` (sliding window). Note: **`fitdecode` does NOT parse TCX** (TCX is XML, FIT is binary). TCX is out of scope for V1; if added later it needs an XML parser (`lxml`).
- Layout: the importable package is **`src`** (`src/{server,cache,models}.py`, `src/parser/{fit,gpx}.py`, `src/analysis/{segments,best_efforts,compliance}.py`), plus `tests/`. Note: naming the package `src` (rather than the conventional `src/pace_trace/` layout) means it installs as a top-level `src` module — fine for local `uv run`, worth revisiting before publishing a wheel.

## Testing

`pytest` (+ `pytest-asyncio`), driven by **real anonymised fixtures** in `tests/fixtures/` (`sample.fit`, `sample.gpx`). Each analysis module gets a test file (`test_parser`, `test_segments`, `test_best_efforts`, `test_compliance`). The DoD of each sprint (see `docs/roadmap.md`) is the acceptance bar — e.g. `detect_segments("sample.fit")` must surface climb/flat/descent on a ride with relief; `best_efforts` must produce a coherent MMP curve.

Known FIT gotcha: FIT timestamps are seconds since **1989-12-31**, not Unix epoch — `fitdecode` handles it, but verify on the first real file.

## Still-open design questions (not yet decided — raise before assuming)

- TCX support beyond FIT/GPX (currently: no).
- Whether overload signals detected from a FIT should feed PACE's `log/signals.md` (this bridge lives on the pace-method side, not here).
- A separate visualisation tool (PNG/SVG) for pace-chat — out of this repo's scope.
- Distance-windowed `best_efforts` for power is niche (best 1km *power* is unusual vs pace); keep it, but it is low-priority.
