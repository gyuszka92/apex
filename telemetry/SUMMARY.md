# Telemetry summary

Totals from my own laps, 2026-07-10 to 2026-11-24: 41 laps across nine side projects, 40 shipped and 1 abandoned. The raw lap log, Fable ledger, and flags stay private because they name the projects and their servers. These tables are the output of `apex.py telemetry` on those logs.

## Laps by route

| Route | Laps | Median min | Best min | Rework rate | Fable calls |
|---|---|---|---|---|---|
| content | 2 | 75 | 71 | 0.50 | 0 |
| debug | 2 | 11714 | 63 | 0.50 | 0 |
| swe-brownfield | 27 | 69 | 18 | 0.52 | 9 |
| swe-greenfield | 10 | 77 | 23 | 0.50 | 0 |

Minutes are active time. The debug median comes from a lap logged before CHANGE-4, when minutes were still wall clock and a multi-day pause counted in full (23,365.7 minutes). Rework rates before CHANGE-13 count every review fix, so they read higher than the current definition would.

## Fable ledger

18 calls: 15 decisive (83%), 3 confirming (16%), 0 wasted.

| Fable job | Calls | Decisive | Confirming | Wasted |
|---|---|---|---|---|
| check | 5 | 2 | 3 | 0 |
| pitstop | 8 | 8 | 0 | 0 |
| plan-audit | 5 | 5 | 0 | 0 |

## Flags

73 friction flags logged with `/apex:flag`; 68 were processed at pit stops and 5 were waiting for the next one.

## Record formats

One line per finished lap in `laps.jsonl`:

```json
{"ts": "2026-11-24T13:21:45+00:00", "project": "example-cli", "id": "006-example-lap", "title": "Example lap", "route": "swe-brownfield", "risk": 45, "presence": "local", "minutes": 83.8, "stages": ["frame", "scout", "plan", "build", "check"], "reworks": 0, "fable_calls": 0, "outcome": "shipped"}
```

One line per Fable call in `ledger.jsonl`:

```json
{"ts": "2026-11-24T18:04:32+00:00", "project": "example-cli", "lap": null, "job": "pitstop", "outcome": "decisive", "note": ""}
```

One line per flag in `flags.md`:

```
- 2026-10-28T10:15:00+00:00 [example-cli/004-example-lap @plan] digest expanded: brief
```
