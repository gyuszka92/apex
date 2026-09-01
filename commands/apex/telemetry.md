---
description: Season view — lap times, rework rates, Fable decisiveness
allowed-tools: [Read, Bash]
---

Run `python "$HOME/.claude/apex/scripts/apex.py" telemetry` and show its output, then add a 3–5 line narration of trends that matter:

- Lap-time trend per route — improving, flat, or degrading?
- Fable decisiveness rate (decisive / total) — below ~40% means the risk thresholds are letting through calls that don't earn their credits; suggest raising them at the next pit stop. Near 100% means we're probably under-using Fable on risky work.
- Rework rate trend — a rework means the work went backwards: a must-have proved FALSE, or build was re-dispatched. Findings that check fixed inline are not counted. Rising rework means plans are getting looser (tighten the specificity test) or briefs vaguer; a flat 0 is what a healthy season looks like.
- Anything worth a pit stop.

Numbers played straight, no cheerleading. If a route just set a personal best, one 🏁 is permitted.
