# Architecture

pace-trace is a Python **MCP server** that turns local activity files (FIT / GPX) into compact, coaching-oriented answers for a host LLM. It exists because raw activity streams (thousands of samples) are unusable directly by an LLM: pace-trace does the deterministic numerical work — slicing, aggregating, curve-fitting, compliance — and returns only small summaries.

## Design principles

### 1. Stateless server, internal cache

The server keeps **no session state**. Every tool receives a `file_path`. A file is parsed once and cached by `(path, mtime)` → `ActivityData`; an unchanged file is never re-parsed, and a changed file (new mtime) is transparently re-parsed on the next call. The cache is a pure optimisation — correctness never depends on it.

The LLM never sends file bytes, only a path. (In a future hosted UI the file is uploaded to a temp directory and the path is passed in; the API is identical.)

### 2. Two-pass pattern — the LLM never sees raw streams

This is the core value proposition.

- **Pass 1 (discovery):** `detect_segments` / `get_laps` return short summaries (~30 tokens per item) — one line per climb/descent/flat or per lap. The LLM reads these and chooses which parts matter for the coaching question.
- **Pass 2 (drill-down):** the LLM calls `segment_by_time` / `segment_by_km` / `check_compliance` / `best_efforts` on the chosen ranges to get exact numbers.

`detect_segments` is called **once per flow**; the LLM keeps the returned list in context. If the file already has manual laps, `get_laps` is usually enough — the athlete has already cut up the activity.

### 3. Addressing by bounds, never by IDs

Discovery tools return the **time bounds** of each segment/lap (and km bounds when GPS is present); drill-down tools take those bounds back. There are **no segment IDs** and nothing segment-related is stored server-side. Consequences:

- The server stays fully stateless even across a multi-call drill-down.
- Re-running `detect_segments` with different thresholds has no side effects.
- **Time is the canonical axis** (every activity has reliable elapsed time; GPS/distance can be missing indoors or noisy). km is offered only when GPS exists. The LLM passes back whichever axis the user spoke in.

### 4. Typed data model, no loose dicts between modules

Everything flows through the dataclasses in `src/models.py`. Dicts appear only at the MCP boundary (tool return values), built from those types.

| Type | Role |
|---|---|
| `Point` | one time-series sample (timestamp, elapsed, distance, optional lat/lon/alt/power/hr/cadence/speed) |
| `Lap` | a lap recorded in the file (manual / auto / session) with its points |
| `Segment` | a homogeneous stretch (climb / descent / flat) detected from the gradient profile |
| `ActivityData` | the whole parsed activity; the unit of caching |

`Lap`/`Segment` carry an internal `id` for logging only — it is **not** part of the MCP contract.

### 5. Decoupled from the PACE method

pace-trace knows nothing about PACE zones, plans, or vocabulary. `check_compliance` is intentionally dumb: the LLM reads the prescription/zones on the PACE side and passes concrete numeric bounds (e.g. `280`, `320` watts) in. **No PACE concept is ever imported into this repo.** This keeps pace-trace usable standalone and swappable.

## Determinism boundary

`best_efforts` and `check_compliance` compute exact ground truth and are **never** delegated to the LLM. The LLM interprets their output; it does not redo the arithmetic.

## A typical flow — debrief with a FIT file

```
1. (host) Strava MCP gives the macro summary of the activity.
2. The activity has intervals → the FIT file is needed for per-interval compliance.
3. parse_activity(path)         → metadata + lap_count
4. get_laps(path)               → laps with their time bounds + stats
5. (PACE side) read the prescription: 4×5 min in Z4
6. (PACE side) read zones.json: Z4 power = [280, 320] W
7. check_compliance(path, metric="power", zone_min=280, zone_max=320,
                    time_start=<lap 2 start>, time_end=<lap 2 end>)  → {pct_in_zone, verdict}
8. repeat for the other work intervals
9. best_efforts(path, metric="power")  → MMP curve as ground truth
10. (LLM) synthesise the debrief
```

## Out of scope (V1)

- HTTP API (the 9-tool contract must stabilise first).
- A Rust rewrite (the Python contract would serve as the spec).
- Visualisation (PNG/SVG) — a separate tool, not this repo.
- TCX support (`fitdecode` is FIT-only; TCX is XML and would need a separate parser).
