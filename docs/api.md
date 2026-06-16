# Tool reference

The MCP surface is **9 tools**. All addressing is by **time/km bounds** (no segment IDs); time is the canonical axis. Each `@mcp.tool()` docstring is load-bearing — it is what the LLM reads to decide which tool to call and with what arguments.

Conventions used below:
- `time_start` / `time_end` accept `"H:MM:SS"` or an integer number of seconds; slices are **inclusive** (`start <= t <= end`).
- Pace is expressed to the caller in **s/km**; it is computed internally on m/s.
- A metric that the file does not carry (e.g. power on a run) yields `null`, never an error.

## Discovery — return bounds + summaries

### `parse_activity(file_path) -> dict`
Parse (or read from cache) and return activity-level metadata.
```
{sport, start_time, duration_sec, distance_m, d_plus_m, avg_power_w, avg_hr_bpm,
 lap_count, has_gps}
```

### `list_activities(folder, sport=None, last_n=None) -> list[dict]`
Index the activity files in a folder, newest first. Reads **cheap header metadata only** — it does not fully parse every file.
```
[{file_path, date, sport, distance_m, duration_sec}, ...]
```

### `get_laps(file_path) -> list[dict]`
The laps recorded in the file, with their bounds and pre-computed stats. Empty if the file has no laps.
```
[{start_time, end_time, start_km?, end_km?, type, duration_sec, distance_m,
  avg_power_w, max_power_w, avg_hr_bpm}, ...]
```

### `detect_segments(file_path, min_climb_gradient_pct=3.0, min_climb_duration_sec=120, min_descent_gradient_pct=2.0, min_descent_duration_sec=60, min_flat_duration_sec=300) -> list[dict]`
Detect climbs / descents / flats from the smoothed gradient profile. **Call once per flow.** Returns `[]` (not an error) for activities without GPS. Thresholds are per-call defaults, not hardcoded.
```
[{start_time, end_time, start_km?, end_km?, type, duration_sec, distance_m,
  d_plus_m, avg_gradient_pct, avg_power_w, avg_hr_bpm}, ...]
```
| Type | Condition | Min duration (default) |
|---|---|---|
| `climb` | gradient ≥ `min_climb_gradient_pct` | `min_climb_duration_sec` |
| `descent` | gradient ≤ −`min_descent_gradient_pct` | `min_descent_duration_sec` |
| `flat` | \|gradient\| below both thresholds | `min_flat_duration_sec` |

## Drill-down — take bounds

### `segment_by_time(file_path, time_start, time_end) -> dict`
### `segment_by_km(file_path, km_start, km_end) -> dict`
Full stats for an arbitrary range (from a discovery result, or straight from a user request like "from km 10 to 15"). `segment_by_km` interpolates the bounds between samples.
```
{start_time, end_time, duration_sec, distance_m, d_plus_m, d_minus_m,
 avg_power_w, max_power_w, avg_hr_bpm, max_hr_bpm, avg_speed_ms,
 avg_cadence_rpm, avg_gradient_pct}
```

### `check_compliance(file_path, metric, zone_min, zone_max, time_start=None, time_end=None, km_start=None, km_end=None, tolerance=0.05) -> dict`
Zone-compliance verdict over a bounded range. Takes bounds and **re-slices internally** — raw points never round-trip through the LLM. The caller supplies the zone bounds; the tool knows nothing about PACE.
- `metric`: `"power"` | `"hr"` | `"pace"`.
- `tolerance` widens the zone by that fraction on each side before counting (`0.05` → `[zone_min×0.95, zone_max×1.05]`).
- `verdict` thresholds on `pct_in_zone`: `met` ≥ 0.90, `partial` ≥ 0.60, else `failed`.
```
{pct_in_zone, avg, max, verdict, issue}   # issue: short string or null
```

### `best_efforts(file_path, metric="power", top_n=3, min_gap_pct=0.5, duration_windows=[...], distance_windows=[...]) -> dict`
Mean-maximal curve (MMP for power): the best rolling average over each window. Deterministic. The series is resampled to 1 Hz with **paused time excluded** before sliding. The `min_gap_pct` non-overlap constraint masks `window × min_gap_pct` seconds after each best, so rank 1 and rank 2 are not near-identical shifted windows.
- Default `duration_windows`: `["5s","30s","1min","5min","10min","20min","1h"]`
- Default `distance_windows`: `["500m","1km","5km","10km"]`
```
{by_duration: [{window, results: [{rank, avg, start_time}]}],
 by_distance: [{window, results: [{rank, avg, start_km}]}]}
```

## Introspection

### `list_cached() -> list[dict]`
**Debug only — do not call during a coaching flow.** Lists the activities currently in the parse cache.
```
[{file_path, cached_at, sport, duration_sec}, ...]
```
