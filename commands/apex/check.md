---
description: CHECK stage — goal-backward verdict on the work, then debrief and close the lap
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, Agent, AskUserQuestion]
---

<objective>
Answer goal-backward: is the brief's promised outcome actually true? Produce VERDICT.md, close the lap, print the lap card. This stage is Gyula's review prosthetic — he reads the verdict, never the raw work.
</objective>

<process>

1. `python "$HOME/.claude/apex/scripts/apex.py" status` — lap dir, risk, thresholds. Read `BRIEF.md`, `PLAN.md` (if any), and the route file's Check section. Diff = `git diff <git_base from lap.json>..HEAD` for code routes; the deliverable file for content.

2. **Pre-filter (free):** run tests/lint/build for code routes. Failures here get fixed before any AI review burns tokens on them (`apex.py rework` + back to build if substantial).
   **Find the project's own verification command before improvising one** — `CLAUDE.md`, then `README.md`, then `.apex/knowledge/`. If one exists and the diff touches what it covers, running it is not optional, and VERDICT.md states the command and its result. If none exists, or the diff falls in a gap the command explicitly does not cover, **say that in the verdict** — an unverifiable must-have is a finding, not a pass. Never build a test suite here to fill the gap; note it and let a future FRAME pick it up.

3. **Verdict, by risk:**
   - **< 30:** pre-filter results ARE the verdict.
   - **30–59:** spawn a fresh general-purpose subagent (inherit model) with brief + must-haves + diff.
   - **≥ `fable_check_threshold`:** spawn the gate — Agent (subagent_type: **apex-fable-gate**) with brief + must-haves + diff: "Goal-backward review. For each must-have: is it actually true in this code/deliverable — not marked done, TRUE? Then: defects a test suite can't catch (design, security, edge cases, wrong assumptions). Verdict PASS / CONCERNS / FAIL, findings with file:line and what-to-do, ≤ 1 page."
     **Identity check:** first line must read `MODEL: claude-fable-5` — anything else means the gate did NOT run: say so loudly, offer retry / explicit sub-billed review (not a Fable gate) / proceed unreviewed. Never continue silently. Only after a confirmed run, log: `apex.py fable --job check --outcome <decisive|confirming|wasted> --note "..."` (decisive = it found something that forced a change).

4. **Manual verification (only when must-haves need Gyula's hands):**
   - **When the lap's `presence` is `remote`, no manual session happens.** Every hands-on must-have goes straight to `.apex/UAT-DEBT.md` (lap id, what to test, exact URL/fixture), and the verdict states it in its own line — "PASS, machine-verified; N checks pending hands-on". Never let a remote lap read as fully verified.
   - Batch every manual step into ONE session at the end of check — never dribble tests through the lap.
   - **A manual step is UI clicks and outcomes visible on screen. Nothing else.** Inspecting a request payload, a log, storage, or any internal state is machine work: write a probe script or a Playwright assertion, or print the value to the console for Gyula to copy. Never send him into the Network tab or devtools.
   - Every step self-contained: the exact URL or fixture is supplied, and the session finds or creates test assets itself (never "find a video that…").
   - A manual test recurring from a previous lap is a signal: propose automating it (Playwright etc.) before deferring or repeating it.
   - **Timestamp the session at its start** (`date -Iseconds`) and derive `actual` from it — never ask Gyula to recall the minutes afterwards. Immediately after the session, AskUserQuestion — was it: too long / about right / could do more — and log it: `apex.py flag --text "[manual-test] est=<X> actual=<Y> verdict=<v>"`. Pitstop calibrates `manual_test_tolerance_minutes` from these flags.
   - If this lap deferred checks into `.apex/UAT-DEBT.md` and they were tested now, mark them done there.

5. Write `<lap_dir>/VERDICT.md` (verdict, findings, pre-filter results). Digest ≤ 15 lines. If CONCERNS/FAIL → AskUserQuestion: Fix now (→ `apex.py rework`, fix inline or re-run build, then re-check the affected must-haves) / Accept and note / Abandon lap.

   **Reconcile `.apex/backlog.md` before closing** (create it if absent): every finding accepted-unfixed is appended as an open item `- [ ]`; every item build marked `[~] built` whose must-haves verified this lap becomes `- [x]` with the lap id. Items still `[~]` at lap end stay `[~]` — built is not done, and the next frame sees the difference.

6. **Debrief (on PASS or accept):**
   - Compound learnings into `.apex/knowledge/<subsystem>.md`: decisions made, patterns established, pitfalls hit, what the verdict caught. Terse, current-state prose — this is what makes lap 10 smarter than lap 1. Dispatch to an M3 worker (same env pattern as build, `--allowedTools "Read,Glob,Grep,Write"` scoped to `.apex/knowledge/`) when configured; do it inline otherwise.
   - `python "$HOME/.claude/apex/scripts/apex.py" stage --name check`
   - `python "$HOME/.claude/apex/scripts/apex.py" lap-end --outcome shipped` (or `abandoned`)

7. **Show the lap card** from lap-end's output, played straight: this lap's minutes/reworks/Fable calls vs. route history median and best. If `personal_best` is true, say so — that's the number Gyula races against.

</process>

End with the Next Up block → `/apex:frame` for the next lap, session line explicit: fresh session in the target project's folder. If status showed ≥ 5 unprocessed flags, add: `/apex:pitstop` — flags are piling up.
