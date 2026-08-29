---
description: SCOUT stage — M3 crew gathers context into SCOUT.md
allowed-tools: [Read, Write, Bash, Glob, Grep, Agent, AskUserQuestion]
---

<objective>
Dispatch cheap context-gathering to the M3 crew; produce `<lap_dir>/SCOUT.md`; digest it for Gyula.
</objective>

<process>

1. `python "$HOME/.claude/apex/scripts/apex.py" status` — get lap dir, route, and `m3_configured`. Read `BRIEF.md` and the route file's Scout section.

2. Write the worker prompt to `<lap_dir>/scout-prompt.md`: the route's scout instructions + the brief's goal/constraints + "Write your findings as markdown to `<lap_dir>/SCOUT.tmp` using the Write tool (also echo them to stdout as backup). ≤ 2 pages." Include relevant `.apex/knowledge/` file contents if they exist.

3. **If `m3_configured` is true**, dispatch the crew (read-only tools + Write for its output file; stdout also captured as backup):
   ```bash
   G() { python "$HOME/.claude/apex/scripts/apex.py" config --get "$1" | tr -d '"'; }
   ANTHROPIC_BASE_URL="$(G minimax_base_url)" ANTHROPIC_AUTH_TOKEN="$(G minimax_key)" \
   ANTHROPIC_API_KEY="" \
   ANTHROPIC_MODEL="$(G minimax_model)" ANTHROPIC_SMALL_FAST_MODEL="$(G minimax_model)" \
   claude -p "$(cat "<lap_dir>/scout-prompt.md")" \
     --allowedTools "Read,Glob,Grep,Write" > "<lap_dir>/scout-stdout.txt"
   ```
   **Never trust exit 0, and never trust output alone.** First check `scout-stdout.txt` for `unrecognized_model` (or any `[claude-code:` error line). That means the configured model was rejected and a *fallback* model answered on the crew key — good-looking output that cost Claude prices. Treat it as a failed dispatch however good the findings are: discard them, report the rejected slug so the config gets fixed, and `apex.py flag --text "crew model rejected, ran on fallback: <slug>"`. Then: the dispatch succeeded only when `SCOUT.tmp` exists, is non-empty, and is on-topic (real file paths for code routes) — verify all three, then rename it to `SCOUT.md`. If the crew skipped the Write but `scout-stdout.txt` holds good findings, promote that to `SCOUT.tmp` first (copy the file — never re-type content). The final artifact name is the success marker; nothing downstream reads a `.tmp`. Empty, missing, or garbage output → one retry with a sharpened prompt; second failure → step 4 fallback plus `apex.py flag --text "M3 scout dispatch failed twice: <symptom>"`.

4. **If M3 is not configured or dispatch failed twice**: run the same prompt via an Explore subagent (search breadth: medium), save its report as `SCOUT.md`, and log `apex.py flag --text "scout ran on Claude sub: <reason>"`.

5. (Output verification happens in step 3 — a `SCOUT.md` that exists is by definition verified.)

6. Digest to ≤ 10 lines: what was found, the recommendation if any, anything surprising. No decision needed unless scout surfaced a conflict — then AskUserQuestion with the options.

7. `python "$HOME/.claude/apex/scripts/apex.py" stage --name scout`

</process>

**Auto-advance:** if step 6 required no decision (the common case), announce "Nothing to decide — advancing to plan" and continue directly: read and follow `~/.claude/commands/apex/plan.md` in this session. If a decision was needed, resolve it, then advance the same way. Scout stops only when the route plan's next stage is **build** — then end with the Next Up block → `/apex:build`, session line: `/clear` first — BRIEF.md and SCOUT.md carry everything forward.
