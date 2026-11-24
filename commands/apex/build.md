---
description: BUILD stage — execute the plan (crew if tight, cockpit if it needs judgment)
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, AskUserQuestion]
---

<objective>
Execute `PLAN.md` (or the brief directly, for risk < 30 laps) with atomic commits. Route to the cheapest engine the spec allows.
</objective>

<process>

1. `python "$HOME/.claude/apex/scripts/apex.py" status` — lap dir, route, m3_configured. Read `PLAN.md` if it exists, else `BRIEF.md`. Read the route file's Build section for the default executor.

2. Choose executor: the plan's `Executor:` marker, overridden by the route default when absent. Crew requires: tight plan + m3_configured + git repo (so damage is revertible).

3. **Crew execution** — dispatch headless M3 in the project directory:
   ```bash
   G() { python "$HOME/.claude/apex/scripts/apex.py" config --get "$1" | tr -d '"'; }
   ANTHROPIC_BASE_URL="$(G minimax_base_url)" ANTHROPIC_AUTH_TOKEN="$(G minimax_key)" \
   ANTHROPIC_API_KEY="" \
   ANTHROPIC_MODEL="$(G minimax_model)" ANTHROPIC_SMALL_FAST_MODEL="$(G minimax_model)" \
   claude -p "$(cat "<lap_dir>/build-prompt.md")" --permission-mode acceptEdits \
     --allowedTools "Read,Glob,Grep,Edit,Write,Bash" > "<lap_dir>/build-log.txt"
   ```
   `build-prompt.md` = PLAN.md + preamble: "Execute this plan exactly. One atomic git commit per Changes item, message = the item title. Run the Verification section before finishing and report results. Deviate only when the plan is factually wrong about the code — record any deviation at the end of your output."
   **Never trust exit 0.** The worker ran only if `build-log.txt` is non-empty AND `git log` shows new commits past the lap's `git_base`. Empty log or no commits = failed dispatch: one retry with the symptom appended to the prompt, then take over in the cockpit (step 4) plus `apex.py flag --text "M3 build dispatch failed: <symptom>"`.
   After a verified worker run: run the plan's Verification commands yourself in the cockpit. Failures → fix inline here (small) or `apex.py rework` and re-dispatch with the failure appended (large).
   **A skipped or missing test is a failure until you have read its skip reason and confirmed it.** A crew report of green says nothing about skips — permission errors, rate limits and missing fixtures turned into skips look green. The build report lists every skip with its verified cause.

4. **Cockpit execution** — implement the plan yourself: atomic commit per Changes item, deviations allowed when the plan is wrong about reality (note them), run Verification at the end.

5. Report: Must-Haves status (✓/✗ each), commits made, deviations. Failures you couldn't fix stay visible — never round up to done.

   **Mark the lists as you go:** any `.apex/ideas.md` or `.apex/issues.md` item this build completed becomes **BUILT (lap `<id>`)** — never DONE. Built means the code exists; DONE means Gyula confirmed it on screen. Untested work must never look finished.

   Gyula's hands-on testing belongs to check's single batched manual session — don't ask him to manually verify mid-build unless the build cannot proceed without it. On a `remote` lap he has no hands to lend: that build is blocked, not paused — stop, say what it needs, and let frame re-scope rather than waiting. When it does happen, the same rules apply: a ≤ 5-line opener before step 1 (what we're trying to learn, what he'll see including the expected warnings and retries, what pass and failure look like); clicks and on-screen outcomes only (state inspection is a probe or a console print); brief, URLs and steps as plain text in a turn with no AskUserQuestion, ending "reply `start` when you begin"; before anything he must answer a specific way (a dialog to deny, a prompt), its instruction alone in its own turn ending "reply `ready`", the trigger only after (doctrine.md); one step per visible outcome; nothing investigated inside the session — surprises are recorded as observations and dug into after the end timestamp; created artefacts deleted afterwards; timestamp at his "start" reply and again at his last-step reply, and log `apex.py flag --text "[manual-test] est=<X> actual=<Y> verdict=<v>"` right then — whichever stage runs the session logs it, never retroactively at check.

   **Any turn asking Gyula to run a command or supply an input** (a key, real data, a reproduction) is written for someone who has not read this session: what it is for, the exact command or where the input comes from, and what to paste back. Check every step against the state he is actually in before sending it — a control that only appears after success is not a starting point.

   **An `[outward]` step is its own AskUserQuestion, at the moment it runs**, naming the exact effect and recipients. A reply to any other prompt — "done", "ok", a look-confirmation — never authorizes it.

   **End by posting the after-BUILD inputs.** Every PLAN `## Gyula's inputs` item scheduled after BUILD goes verbatim, as plain text above the Next Up block — command, shell, elevation, what it unblocks — so he runs it in this sitting while the code is fresh. It does not block the stage; check asks whether it was done. Above it, the project's `milestone:` line from `.apex/project.md`, when present.

6. `python "$HOME/.claude/apex/scripts/apex.py" stage --name build`

</process>

End with the Next Up block → `/apex:check`, fresh session recommended (`/clear` first) so the verdict starts unbiased by build context.
