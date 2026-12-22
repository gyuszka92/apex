# Apex

Apex is the workflow I built for my own side projects with coding agents in Claude Code, mostly ones on a stack I didn't know well. There I needed a process that keeps the code maintainable while the agents write most of it. Every piece of work is a **lap** with a 0–100 risk score, and the score decides how much planning and review the lap gets. Every few weeks a **pit stop** turns the friction I logged and the lap telemetry into at most three changes to Apex itself, each with a metric that says at the next pit stop whether it worked.

The repository holds the commands, the doctrine, the telemetry script, and the [changelog](apex/CHANGELOG.md) of nine pit stops between August and November 2026. The changelog is the most useful file to read: it shows which changes held up, which failed, and what replaced them.

## A lap

```
/apex:frame ──► /apex:scout ──► /apex:plan ──► /apex:build ──► /apex:check
 brief, route,   cheap model     plan written    cheap model if   goal-backward verdict,
 risk score      maps the code   as a prompt;    the plan is      one batched manual test
                                 Fable audits    tight, else the  session, lap card
                                 at risk ≥ 60    main session     (Fable verdict at ≥ 60)
```

Three engines do the work, chosen by what each costs:

| Engine | Model | Used for |
|---|---|---|
| Crew | MiniMax M3, through its Anthropic-compatible API | Reading large codebases, research, executing tight plans |
| Cockpit | The interactive Claude session | Framing, planning, judgment calls during the lap |
| Race engineer | Fable, through a dedicated agent | Plan audits, check verdicts, debugging after two failed hypotheses, pit stops |

## The risk score

Frame scores four things from 0 to 25 and adds them up: how expensive the change is to undo, how much depends on it, how far tests fall short of proving it right, and how new the ground is. The total picks the stages:

| Risk | Plan | Check |
|---|---|---|
| < 30 | skipped, build from the brief | tests and lint only |
| 30–59 | written, not audited | review by a fresh subagent |
| ≥ 60 | written and audited by Fable | Fable verdict on the full diff |

Every Fable call is logged as `decisive`, `confirming`, or `wasted`, so the thresholds can be tuned from evidence. Of 18 logged calls, 15 were decisive and 3 confirming ([telemetry summary](telemetry/SUMMARY.md)).

## A pit stop, by example

Pit stop #4 found that `reworks: 1` appeared on 5 of the last 6 laps. Reading ten laps showed one pattern: the reviewer raised concerns, the agent asked me what to do, I said "fix now", and it fixed two to four findings. No must-have had ever proved false, so the metric carried no information. CHANGE-13 let check fix unambiguous findings itself and log a rework only when work actually went backwards. At pit stop #5 the next five laps read 0/0/1/1/1: two of the 1s were must-haves that had proved false, and the third was logged by mistake.

Every change in the changelog follows the same form: the problem with the evidence, the change, the expected effect, how it gets verified, and its status (open, confirmed, failed, or reverted).

## What is in the repository

- `apex/doctrine.md`: engines, the risk score, when Fable is worth paying for, and the rules for what reaches me.
- `apex/routes/`: stage notes for four kinds of work: existing codebase, new project, debugging, and content.
- `commands/apex/`: the eleven slash commands (`frame`, `scout`, `plan`, `build`, `check`, `next`, `flag`, `idea`, `pitstop`, `telemetry`, `help`).
- `agents/apex-fable-gate.md`: the Fable reviewer. Its first line must name the model it ran on, because the Fable alias once fell back to Sonnet without saying so, and the review looked real.
- `apex/scripts/apex.py`: lap state, telemetry, the Fable ledger, and flags. Python standard library only.
- `telemetry/SUMMARY.md`: totals from my own laps. The raw logs stay private because they name other projects and their servers.

The commands address the user as Gyula, because I wrote them for myself.

## Install

Apex runs inside [Claude Code](https://docs.claude.com/en/docs/claude-code). Copy it into your Claude config directory:

```bash
git clone https://github.com/gyuszka92/apex
mkdir -p ~/.claude/commands ~/.claude/agents
cp -r apex/apex ~/.claude/apex
cp -r apex/commands/apex ~/.claude/commands/apex
cp apex/agents/apex-fable-gate.md ~/.claude/agents/
cp apex/config.example.json ~/.claude/apex/config.json
```

Set a MiniMax key for the crew with `python ~/.claude/apex/scripts/apex.py config --set minimax_key=<key>`; without one, crew work runs on the Claude subscription and logs a flag. Then run `/apex:help` in any project, and `/apex:frame <what to build>` to start a lap. Project state lives in `.apex/` inside each project; telemetry collects in `~/.claude/apex/telemetry/`.

## Influences

Apex started from two Claude Code workflow systems I used as references: [GSD](https://github.com/gsd-build/get-shit-done) by Lex Christopherson, for the stage commands, goal-backward checks and atomic commits, and Roland Tolnay's [Mindsystem](https://github.com/rolandtolnay/mindsystem), for the 0–100 plan risk score, per-subsystem knowledge files, batched manual testing with inline fixes, and plans written as prompts. The engine split, the Fable gate and the pit-stop loop are my own.
