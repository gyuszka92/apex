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

End with the Next Up block:

```
---
## ▶ Next Up
`/apex:<next stage per route plan>` — <one-line what it does for THIS lap>
---
**Also available:**
- `/apex:flag <note>` — log workflow friction, zero discussion
---
```

If risk < 30 the plan stage is skipped — Next Up goes straight to `/apex:build`.
