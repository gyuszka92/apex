---
description: APEX command reference and the lap loop
allowed-tools: [Read, Bash]
---

Show this reference (run `python "$HOME/.claude/apex/scripts/apex.py" status` first and note the active lap, M3 configuration state, and flag count at the top):

```
FRAME ──► SCOUT ──► PLAN ──► BUILD ──► CHECK (+ debrief, lap card)
cockpit    crew     cockpit   crew/     Fable when risky —
                    (+Fable   cockpit   your review prosthetic
                    if risky)
```

| Command | What it does |
|---|---|
| `/apex:next` | Where am I, what do I run next — start here when lost |
| `/apex:frame <desc>` | Start a lap: route, risk score, BRIEF.md |
| `/apex:scout` | M3 crew gathers context → SCOUT.md |
| `/apex:plan` | Plan-as-prompt; Fable audit when risk ≥ 60 |
| `/apex:build` | Execute: M3 crew if the plan is tight, cockpit otherwise |
| `/apex:check` | Goal-backward verdict, debrief, lap card |
| `/apex:flag <note>` | One-line friction capture — never breaks flow |
| `/apex:idea <idea>` | One-line feature idea into `.apex/ideas.md` — frame offers its top item first |
| `/apex:pitstop` | Weekly: turn flags + telemetry into ≤ 3 workflow changes |
| `/apex:telemetry` | Season view: lap times, rework, Fable decisiveness |

Stages are risk-gated, not mandatory: risk < 30 skips PLAN, < 30 gets tests-only CHECK, ≥ 60 brings in Fable. Routes: swe-brownfield, swe-greenfield, content, debug (`~/.claude/apex/routes/`).

One-time setup: `python "$HOME/.claude/apex/scripts/apex.py" config --set minimax_key=<minimax-subscription-key>` (the Token Plan key from platform.minimax.io, starts with `sk-cp-`) — until then, crew work falls back to the Claude sub and auto-flags itself.
