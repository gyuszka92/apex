---
description: Process flags + telemetry into workflow improvements — run OUTSIDE project work
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, Agent, AskUserQuestion]
---

<objective>
The dedicated workflow-evolution session. Gyula never mixes this with project work and never reviews workflow diffs — he approves change digests here, and next week's laps validate them empirically.
</objective>

<process>

1. Guard: `python "$HOME/.claude/apex/scripts/apex.py" status` — if a lap is active in this directory, warn that pit stops belong outside project work; offer to continue anyway.

2. Read the evidence: `~/.claude/apex/telemetry/flags.md`, `laps.jsonl`, `ledger.jsonl`, and `~/.claude/apex/CHANGELOG.md`. If `[manual-test]` flags are present, calibrate `manual_test_tolerance_minutes` in `~/.claude/apex/config.json` from their verdicts (too-long → lower toward the actual minutes; could-do-more → raise) — this is routine tuning, not one of the session's 3 changes.

3. **Check previous changes first:** for each prior changelog entry with an unresolved "how we'll know" metric, report whether the metric moved. A change that didn't work → propose reverting it (a revert counts as one of this session's changes).

4. This analysis is a standing Fable job. If this session isn't already running on Fable, spawn the gate (Agent, subagent_type: **apex-fable-gate**) with the evidence: "Find the highest-leverage workflow problems. Patterns across flags, telemetry anomalies (rework spikes, duration outliers, wasted Fable calls, digest expansions). Return at most 3 proposed changes." Verify its first-line `MODEL: claude-fable-…` identity like any Fable gate (the id must *start* with `claude-fable-`; any Fable release passes). Log it: `apex.py fable --job pitstop --outcome <tag>`.

5. Propose **at most 3 changes**, each as a digest:
   - **Problem observed** — quoted flags / telemetry numbers
   - **Change** — which APEX file, what edit, in one sentence
   - **Expected effect** — behavioral, not aspirational
   - **How we'll know** — the metric or flag-pattern that will confirm it by next pit stop
   AskUserQuestion per change: Approve / Reject / Adjust.

6. Apply approved changes to the APEX files (`~/.claude/commands/apex/`, `~/.claude/apex/`). Append each to `~/.claude/apex/CHANGELOG.md`:
   ```
   ## Pit stop #<p> — <date>
   - CHANGE-<n>: <change> | file: <path> | expected: <effect> | verify-by: <metric> | status: open
   ```
   `<p>` counts pit stops; `<n>` continues the one CHANGE series across all pit stops (next number after the highest in the changelog). Never label a change with the pit stop's number.
   Mark verified entries from step 3 as `status: confirmed` or `status: reverted`.

7. Archive processed flags: move the contents of `flags.md` under a `## Processed <date>` heading in `flags-processed.md`, each flag suffixed with `→ CHANGE-<n>` or what became of it, leaving `flags.md` empty.

</process>

`/apex:pitstop revert CHANGE-<n>` — read that changelog entry, apply the inverse edit, mark `status: reverted`.

End with: changes applied, what to watch for during next week's laps, Next Up → back to racing (`/apex:next`).
