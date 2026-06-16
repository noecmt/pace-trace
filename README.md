# pace-trace

An MCP server that analyses local **FIT / GPX** activity files at **segment granularity** and returns compact, coaching-oriented summaries to a host LLM.

It is the missing link between *"I have the raw streams"* and *"I can coach this"*: where the Strava MCP returns a whole activity in bulk (thousands of raw rows), pace-trace slices it into climbs / descents / flats / laps, computes a power-or-pace curve, and issues a zone-compliance verdict — without ever sending raw point streams back to the LLM.

Standalone tool: usable on its own, or plugged into the PACE coaching agent (`../pace-method`) via host MCP config. It has **no knowledge of the PACE method** — the LLM passes concrete zone bounds in; pace-trace stays a dumb, decoupled analyser.

## Status

Early development. **Sprint 0 complete** (data model + cache + project scaffold). Parsing, analysis, and the MCP surface land in Sprints 1–5.

## Design docs

- [`docs/architecture.md`](docs/architecture.md) — design principles and a typical flow.
- [`docs/api.md`](docs/api.md) — the 9-tool reference.
- [`docs/roadmap.md`](docs/roadmap.md) — Sprints 0→5 and status.
- [`CLAUDE.md`](CLAUDE.md) — agent guide; the **Contract decisions** section is authoritative where it conflicts with the docs.

(`docs/internals/` holds private working notes and is gitignored.)

## Stack

Python ≥ 3.11, [`uv`](https://docs.astral.sh/uv/), FastMCP, `fitdecode`, `gpxpy`, `numpy`.

```bash
uv sync                       # install deps (incl. dev)
uv run pytest                 # run the test suite
uv run pace-trace             # start the MCP server (Sprint 4+)
```

## The 9 tools

`parse_activity` · `list_activities` · `get_laps` · `detect_segments` · `segment_by_km` · `segment_by_time` · `check_compliance` · `best_efforts` · `list_cached`

Everything is addressed by **time/km bounds** (no segment IDs); time is the canonical axis.

## License

MIT — see [`LICENSE`](LICENSE).
