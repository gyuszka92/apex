---
description: Start an APEX lap — frame the work, pick route, score risk
argument-hint: "[what to build / fix / create]"
allowed-tools: [Read, Write, Bash, Glob, Grep, AskUserQuestion]
---

<objective>
Open a new lap: capture intent, choose route and risk, write BRIEF.md, hand off to the right next stage.
</objective>

<process>

1. Read `~/.claude/apex/doctrine.md`. Run `python "$HOME/.claude/apex/scripts/apex.py" status` — if a lap is already active, stop and point to `/apex:next`.

2. If `$ARGUMENTS` is empty, ask what we're working on. From the description, tentatively pick a route (`swe-brownfield` | `swe-greenfield` | `content` | `debug`) and read its file in `~/.claude/apex/routes/`.

3. Ask ONLY the questions whose answers change the plan — max 4, via AskUserQuestion, batched. Typical: definition of done, scope boundary, hard constraints. Skip anything already clear from the description or `.apex/knowledge/`. Never interrogate for completeness.

4. Score risk 0–100 using the doctrine rubric (reversibility + blast radius + verifiability gap + familiarity gap).

5. Start the lap:
   ```bash
   python "$HOME/.claude/apex/scripts/apex.py" lap-start --title "<short title>" --route <route> --risk <NN>
   ```

6. Write `<lap_dir>/BRIEF.md`:
   - **Goal** — one paragraph, outcome-framed (what will be TRUE when done)
   - **Definition of done** — checkboxes, each independently verifiable
   - **Constraints** — tech, tone, budget, whatever binds
   - **Out of scope** — explicit, prevents drift
   - **Route plan** — route, risk, which stages run (from route file + doctrine thresholds), which engine runs each

7. Show a digest (≤ 10 lines): goal in one line, definition of done, route/risk, stage plan with engines — then AskUserQuestion: Proceed / Adjust. If he asks to expand anything, show it and run `apex.py flag --text "digest expanded: brief"`.

8. On approval: `python "$HOME/.claude/apex/scripts/apex.py" stage --name frame`

</process>

**After approval, don't stop — auto-advance.** Announce "Brief locked — advancing to <stage>" and continue directly into the next stage per the route plan: read and follow `~/.claude/commands/apex/<stage>.md` in this same session. Stages only stop at decision points, and an approved brief has none left.

Session boundaries: frame → scout → plan run in this session. If the route plan's next stage is **build** (risk < 30 skips plan), stop instead and end with the Next Up block:

```
---
## ▶ Next Up
`/apex:build` — <one line, what it builds for THIS lap>
<sub>`/clear` first — BRIEF.md carries everything forward</sub>
---
**Also available:**
- `/apex:flag <note>` — log workflow friction, zero discussion
---
```
