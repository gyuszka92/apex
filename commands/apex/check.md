---
description: CHECK stage — goal-backward verdict on the work, then debrief and close the lap
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, Agent, AskUserQuestion]
---

<objective>
Answer goal-backward: is the brief's promised outcome actually true? Produce VERDICT.md, close the lap, print the lap card. This stage is Gyula's review prosthetic — he reads the verdict, never the raw work.
</objective>

<process>

1. `python "$HOME/.claude/apex/scripts/apex.py" status` — lap dir, risk, thresholds. Read `BRIEF.md`, `PLAN.md` (if any), and the route file's Check section. Diff = `git diff <git_base from lap.json>..HEAD` for code routes; the deliverable file for content.

2. **Pre-filter (free):** run tests/lint/build for code routes. Failures here get fixed before any AI review burns tokens on them — inline, which is not a rework; only going back to build is (`apex.py rework` then).
   **Offline only.** The pre-filter runs commands that need no network and no live account. A live suite runs only when PLAN.md's Verification names it, and the digest says so before it starts — a live run leaves debris and burns rate limits.
   **Find the project's own verification command before improvising one** — `CLAUDE.md`, then `README.md`, then `.apex/knowledge/`. If one exists and the diff touches what it covers, running it is not optional, and VERDICT.md states the command and its result. If none exists, or the diff falls in a gap the command explicitly does not cover, **say that in the verdict** — an unverifiable must-have is a finding, not a pass. Never build a test suite here to fill the gap; note it and let a future FRAME pick it up.

3. **Verdict, by risk:**
   - **< 30:** pre-filter results ARE the verdict.
   - **30–59:** spawn a fresh general-purpose subagent (inherit model) with brief + must-haves + diff, and the line: "Never open credential files (`~/.config`, `.env`, `*.local.json`, key fields in config files) — the diff and repo are your evidence."
   - **≥ `fable_check_threshold`:** spawn the gate — Agent (subagent_type: **apex-fable-gate**) with brief + must-haves + diff: "Goal-backward review. For each must-have: is it actually true in this code/deliverable — not marked done, TRUE? Then: defects a test suite can't catch (design, security, edge cases, wrong assumptions). Verdict PASS / CONCERNS / FAIL, findings with file:line and what-to-do, ≤ 1 page."
     **Identity check:** first line must read `MODEL: claude-fable-…` — the id has to *start* with `claude-fable-`, so any Fable release passes (the agent tracks the `fable` alias); anything else means the gate did NOT run: say so loudly, offer retry / explicit sub-billed review (not a Fable gate) / proceed unreviewed. Never continue silently. Only after a confirmed run, log: `apex.py fable --job check --outcome <decisive|confirming|wasted> --note "..."` (decisive = it found something that forced a change).

4. **Manual verification (only when must-haves need Gyula's hands):**
   - **When the lap's `presence` is `remote`, no manual session happens.** Every hands-on must-have goes straight to `.apex/UAT-DEBT.md` (lap id, what to test, exact URL/fixture), and the verdict states it in its own line — "PASS, machine-verified; N checks pending hands-on". Never let a remote lap read as fully verified.
   - **After-BUILD inputs first:** build posted them; ask whether each was done. Re-post a missing one exactly as PLAN states it — never re-derive the command.
   - Batch every manual step into ONE session at the end of check — never dribble tests through the lap.
   - **A manual step is UI clicks and outcomes visible on screen. Nothing else.** Inspecting a request payload, a log, storage, or any internal state is machine work: write a probe script or a Playwright assertion, or print the value to the console for Gyula to copy. Never send him into the Network tab or devtools.
   - Every step self-contained: the exact URL or fixture is supplied, and the session finds or creates test assets itself (never "find a video that…").
   - A manual test recurring from a previous lap is a signal: propose automating it (Playwright etc.) before deferring or repeating it.
   - **Open with a ≤ 5-line brief, before step 1** — what we are trying to learn, what he will see (including the console warnings, retries and error states that are *expected* and are not the bug), and what a pass and a failure each look like. Lift it from the plan's Manual gate section; a session that goes straight to "click here, paste this" leaves him guessing at every screen.
   - **Deliver the brief, URLs and every step as plain text in a turn that ends without any AskUserQuestion**, closing with "reply `start` when you begin". Prose placed before an AskUserQuestion gets condensed away in the terminal, links included.
   - **A step he must answer a specific way gets its own turn.** Before running anything that opens a dialog he must deny or a prompt he must answer, post that one instruction alone, ending "reply `ready`", and run the trigger only after his `ready` (doctrine.md). An instruction inside the brief, or repeated after the dialog opened, does not count.
   - **One step per visible outcome the lap added** — add, edit, delete, each error state a must-have names. A single "look at it" is not a session.
   - **Nothing gets investigated inside the session.** Anything surprising is written down as an observation and the steps continue; digging into it starts after the end timestamp is taken. The measured minutes are hands-on minutes, or they measure nothing.
   - **The session deletes every artefact it created** (test tasks, entries, records) once the look is done, and the verdict says so — kept test data pollutes his real reports.
   - **Timestamp the session at Gyula's "start" reply** (`date -Iseconds`), not when the steps are posted, and take the end timestamp at his reply to the last step — never ask Gyula to recall the minutes afterwards. Immediately after the session, AskUserQuestion — was it: too long / about right / could do more — and log it: `apex.py flag --text "[manual-test] est=<X> actual=<Y> verdict=<v>"`. Pitstop calibrates `manual_test_tolerance_minutes` from these flags.
   - If this lap deferred checks into `.apex/UAT-DEBT.md` and they were tested now, mark them done there.
   - **Spend leftover budget draining BUILT.** If the session comes in under `manual_test_tolerance_minutes` and `.apex/ideas.md` or `.apex/issues.md` holds BUILT or VERIFIED items reachable from the same screens, append them as extra steps and promote what passes to DONE. He is already in the app; that is the cheapest confirmation those items will ever get.

5. Write `<lap_dir>/VERDICT.md` (verdict, findings, pre-filter results). Digest ≤ 15 lines.

   **On CONCERNS/FAIL, fix what is clearly right — don't ask.** A finding whose fix is unambiguous gets fixed inline here, the must-haves it touches re-verified, and the digest reports what was fixed and what was left open. AskUserQuestion is reserved for the three findings that are genuinely Gyula's call: a fix shaped like a **suppression** (a guard, fallback, retry or default that hides the symptom rather than the cause), a finding you **disagree with or can't verify**, and **abandoning the lap** — each asked as a consequence, not a mechanism (doctrine.md, "Technical decisions stay in the cockpit"). A finding fixed here is not a rework — it is the check loop doing its job. When the fixes move HEAD and PLAN has an install or update input, re-post that input verbatim right after the fix commits, so he reinstalls in this sitting.

   `apex.py rework` is logged only when the work goes backwards: a must-have turned out **FALSE**, or build is **re-dispatched**. That keeps the counter meaningful — a clean lap ends at 0, and a 1 means something was actually missed upstream.

   **Reconcile `.apex/ideas.md` and `.apex/issues.md` before closing** — state transitions only. State is a word: **OPEN** → **BUILT** (code landed, nothing looked at it) → **VERIFIED** (a machine journey drove it, naming the journey) → **DONE** (Gyula confirmed it on screen). Every BUILT item this lap's review drove becomes VERIFIED; only the manual session promotes anything to DONE.

   **Check never adds items to either list.** Findings left unfixed go under `## Candidates` in VERDICT.md, one line each in plain language; the next frame offers them and Gyula picks what enters `issues.md`.

   **Anything Gyula assigns to the next lap** during check ("leave it for lap 4", "next time") goes under `## Next lap` in VERDICT.md, in his words — never only under Candidates. The next frame puts it in scope by default.

6. **Debrief (on PASS or accept):**
   - Compound learnings into `.apex/knowledge/<subsystem>.md`: decisions made, patterns established, pitfalls hit, what the verdict caught. Terse, current-state prose — this is what makes lap 10 smarter than lap 1. Dispatch to an M3 worker (same env pattern as build, `--allowedTools "Read,Glob,Grep,Write"` scoped to `.apex/knowledge/`) when configured; do it inline otherwise.
   - `python "$HOME/.claude/apex/scripts/apex.py" stage --name check`
   - `python "$HOME/.claude/apex/scripts/apex.py" lap-end --outcome shipped` (or `abandoned`)

7. **Show the lap card** from lap-end's output, played straight: this lap's minutes/reworks/Fable calls vs. route history median and best. If `personal_best` is true, say so — that's the number Gyula races against. Close the card with the project's `milestone:` line from `.apex/project.md`, when present.

</process>

End with the Next Up block → `/apex:frame` for the next lap, session line explicit: fresh session in the target project's folder. If status showed ≥ 5 unprocessed flags, add: `/apex:pitstop` — flags are piling up.
