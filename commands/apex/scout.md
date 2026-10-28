---
description: SCOUT stage — M3 crew gathers context into SCOUT.md
allowed-tools: [Read, Write, Bash, Glob, Grep, Agent, AskUserQuestion]
---

<objective>
Dispatch cheap context-gathering to the M3 crew; produce `<lap_dir>/SCOUT.md`; digest it for Gyula.
</objective>

<process>

1. `python "$HOME/.claude/apex/scripts/apex.py" status` — get lap dir, route, and `m3_configured`. Read `BRIEF.md` and the route file's Scout section.

2. Write the worker prompt to `<lap_dir>/scout-prompt.md`: the route's scout instructions + the brief's goal/constraints + relevant `.apex/knowledge/` file contents if they exist. Three things make the difference between a cheap scout and a runaway one — include all of them:
   - **Seed the entry points.** Name the files and symbols you already believe matter (from the brief, the knowledge files, a quick Grep of your own). A worker handed a starting set reads; a worker handed only a goal hunts, and hunting is what burns the quota window. Say explicitly that the list is a starting point, not a boundary.
   - **Ask for the answer, not a survey.** State the specific questions the plan will need answered — at most 5. An enumerating question ("list every place that…") asks for the count, the three worst cases and the grep pattern, not the full list. A scout that returns everything it saw has not done the filtering that makes it useful.
   - **Size the budget to the questions.** Give each question a line cap and state their sum as the lap's budget at the top of the prompt (`Budget: <N> lines`). Small laps stay small; a wide question earns its lines explicitly.
   - **Write early, refine in place.** "Write your findings to `<lap_dir>/SCOUT.tmp` with the Write tool as soon as you have a first pass, then refine that file as you learn more (also echo the final version to stdout as backup). Hard budget: **<N> lines**. If you're over, cut — a scout longer than the plan it feeds is a failed scout."

3. **If `m3_configured` is true**, dispatch the crew (read-only tools + Write for its output file; stdout also captured as backup):
   ```bash
   G() { python "$HOME/.claude/apex/scripts/apex.py" config --get "$1" | tr -d '"'; }
   ANTHROPIC_BASE_URL="$(G minimax_base_url)" ANTHROPIC_AUTH_TOKEN="$(G minimax_key)" \
   ANTHROPIC_API_KEY="" \
   ANTHROPIC_MODEL="$(G minimax_model)" ANTHROPIC_SMALL_FAST_MODEL="$(G minimax_model)" \
   claude -p "$(cat "<lap_dir>/scout-prompt.md")" \
     --allowedTools "Read,Glob,Grep,Write" > "<lap_dir>/scout-stdout.txt"
   ```
   **Never trust exit 0.** The dispatch succeeded only when `SCOUT.tmp` exists, is non-empty, and is on-topic (real file paths for code routes) — verify all three, then rename it to `SCOUT.md`. If the crew skipped the Write but `scout-stdout.txt` holds good findings, promote that to `SCOUT.tmp` first (copy the file — never re-type content). The final artifact name is the success marker; nothing downstream reads a `.tmp`. Empty, missing, or garbage output → one retry with a sharpened prompt; second failure → step 4 fallback plus `apex.py flag --text "M3 scout dispatch failed twice: <symptom>"`.
   **Check the size once it's promoted:** if `SCOUT.md` exceeds the budget stated in `scout-prompt.md`, keep it — a long scout still beats no scout — but log `apex.py flag --text "scout over budget: <actual> of <budget> lines"`. Repeated overruns mean the prompt isn't scoping the question tightly enough, which is a pit-stop fix, not a lap-time one.

4. **If M3 is not configured or dispatch failed twice**: run the same prompt via an Explore subagent (search breadth: medium), save its report as `SCOUT.md`, and log `apex.py flag --text "scout ran on Claude sub: <reason>"`.

5. (Output verification happens in step 3 — a `SCOUT.md` that exists is by definition verified.)

6. Digest to ≤ 10 lines: what was found, the recommendation if any, anything surprising. No decision needed unless scout surfaced a conflict — then AskUserQuestion with the options.

7. `python "$HOME/.claude/apex/scripts/apex.py" stage --name scout`

</process>

**Auto-advance:** if step 6 required no decision (the common case), announce "Nothing to decide — advancing to plan" and continue directly: read and follow `~/.claude/commands/apex/plan.md` in this session. If a decision was needed, resolve it, then advance the same way. Scout stops only when the route plan's next stage is **build** — then end with the Next Up block → `/apex:build`, session line: `/clear` first — BRIEF.md and SCOUT.md carry everything forward.
