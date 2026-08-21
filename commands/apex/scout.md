---
description: SCOUT stage — M3 crew gathers context into SCOUT.md
allowed-tools: [Read, Write, Bash, Glob, Grep, Agent, AskUserQuestion]
---

<objective>
Dispatch cheap context-gathering to the M3 crew; produce `<lap_dir>/SCOUT.md`; digest it for Gyula.
</objective>

<process>

1. `python "$HOME/.claude/apex/scripts/apex.py" status` — get lap dir, route, and `m3_configured`. Read `BRIEF.md` and the route file's Scout section.

2. Write the worker prompt to `<lap_dir>/scout-prompt.md`: the route's scout instructions + the brief's goal/constraints + "Write your findings as markdown to stdout. ≤ 2 pages." Include relevant `.apex/knowledge/` file contents if they exist.

3. **If `m3_configured` is true**, dispatch the crew (read-only tools, output captured to file):
   ```bash
   G() { python "$HOME/.claude/apex/scripts/apex.py" config --get "$1" | tr -d '"'; }
   ANTHROPIC_BASE_URL="$(G minimax_base_url)" ANTHROPIC_AUTH_TOKEN="$(G minimax_key)" \
   ANTHROPIC_API_KEY="" \
   ANTHROPIC_MODEL="$(G minimax_model)" ANTHROPIC_SMALL_FAST_MODEL="$(G minimax_model)" \
   claude -p "$(cat "<lap_dir>/scout-prompt.md")" \
     --allowedTools "Read,Glob,Grep" > "<lap_dir>/SCOUT.md"
   ```
   If the call errors, fall back to step 4 and flag: `apex.py flag --text "M3 scout dispatch failed: <error>"`.

4. **If M3 is not configured**: run the same prompt via an Explore subagent (search breadth: medium), save its report as `SCOUT.md`, and log `apex.py flag --text "scout ran on Claude sub (no M3 key)"`.

5. Sanity-check SCOUT.md (non-empty, on-topic, real file paths for code routes). Garbage → one retry with a sharpened prompt, then fall back to step 4.

6. Digest to ≤ 10 lines: what was found, the recommendation if any, anything surprising. No decision needed unless scout surfaced a conflict — then AskUserQuestion with the options.

7. `python "$HOME/.claude/apex/scripts/apex.py" stage --name scout`

</process>

End with the Next Up block → `/apex:plan` (or `/apex:build` if the route plan skips planning).
