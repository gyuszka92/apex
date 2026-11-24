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

3. **Presence** — `local` (at the computer) or `remote` (driving from the phone). Status reports `last_presence`; offer that as the pre-selected first option in the batched question below, so a normal lap is one confirming tap. Presence is fixed for the whole lap.

   `remote` means the manual-test budget is **0** — no browser, no device, no app under his hands. It does not mean less ambitious work; it means the lap's done-checkboxes must be machine-verifiable, or their verification is explicitly deferred.

   Read the project's declared `manual_surface` (in `.apex/knowledge/` or `.apex/project.md`) — one line saying what verifying this project actually takes, e.g. *"browser extension, must be side-loaded in Chrome on the desktop"*. If the project has none and this lap touches anything hands-on, ask for it once and write it there; every later lap reads it instead of re-deriving it.

   **Milestone.** `.apex/project.md` carries one line `milestone: <goal in his words> | laps_left: <N>`. If it is missing, ask once for the goal he actually cares about. Every frame rewrites `laps_left` with your estimate after scoping, and says in one line why when N went up. Show the line in the digest.

4. **Two lists, two owners.** `.apex/ideas.md` is Gyula's — feature ideas in his words and his order, captured with `/apex:idea`; no stage ever adds to it. `.apex/issues.md` holds what laps found, and only items he picked. A legacy `.apex/backlog.md` gets split into the two at the first frame that meets it (his ideas → ideas.md, lap findings → issues.md, the old file renamed `backlog-legacy.md`), shown in the digest.

   **State is a word, not a glyph**, in both files — OPEN (not built), BUILT (code landed, nothing has looked at it), VERIFIED (a machine journey drove it, a person has not), DONE (Gyula confirmed it on screen).

   **Count the unconfirmed work**: pending entries in `.apex/UAT-DEBT.md` **plus** BUILT items in both lists. At ≥ 3 combined, propose making this lap (or the next) a **UAT sweep**: one short lap that is only the batched manual session, everything pre-prepared. Only when presence is `local` — a sweep is by definition hands-on work.

   **His ideas come first.** When the proposed topic is not the top OPEN item of `ideas.md`, the topic question's first option is that top item and the proposal comes second, labelled with its origin ("from lap 013's check"). Never proceed on a follow-up of the last lap without that comparison on screen — a skimmed frame must land on his #1, not on the latest bug.

   **The last lap's `## Next lap` items** (previous VERDICT.md) are his decisions, already made: they go into the brief's Definition of done by default and are named in the digest. Never offer them as candidates, and never put them under Out of scope without his explicit no.

   **The last lap's candidates** — the `## Candidates` section of the previous VERDICT.md — go into one multiSelect question; what he picks is appended OPEN to `issues.md`, the rest stay in the verdict and die there.

   Ask ONLY the questions whose answers change the plan — max 4, via AskUserQuestion, batched. Presence is always the first of them; the rest are typically the topic choice, the candidates, definition of done, scope boundary. Skip anything already clear from the description or `.apex/knowledge/`. Never interrogate for completeness.

   When presence is `remote`, scope toward what can be finished: prefer work whose done-checkboxes a test, build, or probe can settle, and say plainly when a candidate item can't be closed from the phone.

5. Score risk 0–100 using the doctrine rubric (reversibility + blast radius + verifiability gap + familiarity gap). Presence never moves the risk score — the verifiability gap asks whether anything *can* prove the work right, not where Gyula is sitting.

6. Start the lap:
   ```bash
   python "$HOME/.claude/apex/scripts/apex.py" lap-start --title "<short title>" --route <route> --risk <NN> --presence <local|remote>
   ```

7. Write `<lap_dir>/BRIEF.md`:
   - **Goal** — one paragraph, outcome-framed (what will be TRUE when done)
   - **Definition of done** — checkboxes, each independently verifiable
   - **Constraints** — tech, tone, budget, whatever binds
   - **Out of scope** — explicit, prevents drift
   - **Route plan** — route, risk, presence, which stages run (from route file + doctrine thresholds), which engine runs each
   - **Manual test load** — estimated minutes of Gyula-hands-on verification and which done-checkboxes need it (0 if fully machine-verifiable). Count clicks and on-screen outcomes only; anything requiring a payload, log, or internal state to be read is machine work and belongs in the estimate as zero. Retyping values already on the machine (sessions, settings, paths) is not a manual step either: it becomes a script in the plan, and the estimate counts only running it.

8. Compare the estimate against the lap's budget: `manual_test_tolerance_minutes` (from status config) when `local`, **0** when `remote`. Over budget, the digest must say so and the approval question offers ways down: **defer features** to a later lap, or **defer the human verification** — those checkboxes ship machine-verified this lap and the deferred manual checks are appended to `.apex/UAT-DEBT.md` (one line each: lap id, what to test, exact URL/fixture). A third option, **accept the long session** knowingly, exists only when `local`; over budget on a remote lap there is no session to accept.

9. Show a digest (≤ 10 lines): goal in one line, definition of done, route/risk/presence, stage plan with engines, manual-test estimate — then AskUserQuestion: Proceed / Adjust. If he asks to expand anything, show it and run `apex.py flag --text "digest expanded: brief"`.

10. On approval: `python "$HOME/.claude/apex/scripts/apex.py" stage --name frame`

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
