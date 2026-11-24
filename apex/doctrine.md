# APEX doctrine — engines, risk, and when Fable earns its credits

## Engines

| Engine | Billed to | Use for |
|---|---|---|
| **Crew (MiniMax M3)** | OpenRouter (pay-per-token) | Token-heavy, judgment-light: codebase/doc scouting (1M context), research fan-out, first drafts, executing tight plans, knowledge compounding |
| **Cockpit (Sonnet/Opus)** | Claude sub | The interactive session: framing, routing, digesting, moderate-stakes implementation |
| **Race engineer (Fable 5)** | Metered credits | Judgment only: plan audits, CHECK verdicts on complex diffs, debugging escalation, pit stops |

**Fable reads much, writes little.** It consumes context and emits verdicts, plans, diagnoses — never bulk output.

## Risk score (0–100)

Score each 0–25, sum:
1. **Reversibility** — how expensive to undo? (typo=0 … schema/public API/security=25)
2. **Blast radius** — how much depends on this? (isolated file=0 … core module, customer-facing=25)
3. **Verifiability gap** — can tests prove it right? (fully testable=0 … only judgment can tell=25)
4. **Familiarity gap** — how well does the knowledge base cover this ground? (well-trodden=0 … new domain=25)

## Thresholds (config-driven, defaults shown)

| Risk | PLAN stage | CHECK stage |
|---|---|---|
| < 30 | Skipped — build from the brief | Tests/lint only |
| 30–59 | Cockpit writes plan, no audit | Fresh subagent review (sub-billed) |
| ≥ 60 | Cockpit writes plan, **Fable audits** | **Fable verdict** on the full diff |

## The Fable rubric

Spend Fable only when ALL four lean yes:
1. **Expensive to reverse** — architecture, data model, public API, security, customer-visible.
2. **Cheap verification impossible** — no test can tell you it's wrong; only judgment can.
3. **Judgment-dense, token-light** — "read a lot, decide, write a page."
4. **User can't review it himself** — Fable as reviewer is insurance exactly where Gyula is uninsured.

Never spend Fable on: retrieval, summarization, boilerplate, drafts, mechanical refactors, test generation, anything a linter or test suite catches, anything M3 gets right 9/10 times with cheap rework.

**Standing Fable jobs:** plan-audit, check, debug (escalate only after the cockpit has killed two hypotheses), pitstop. Everything else must justify itself against the rubric.

**Always log Fable calls** immediately after use, tagging the outcome honestly:
- `decisive` — the call changed what happened (found a real gap, redirected the approach)
- `confirming` — agreed with what we'd have done anyway
- `wasted` — added nothing

```bash
python ~/.claude/apex/scripts/apex.py fable --job <job> --outcome <tag> --note "<what it found>"
```

This ledger is how Gyula learns which Fable calls are worth paying for. Never skip it, never flatter it.

## Presence

Every lap records where Gyula is: **`local`** (at the computer) or **`remote`** (driving from the phone). Frame asks once, defaulting to the previous lap's answer; it never changes mid-lap.

Presence sets the manual-test budget — `manual_test_tolerance_minutes` when local, **0** when remote — and nothing else. It is not a risk input: the verifiability gap asks whether anything *can* prove the work right, not where he is sitting. Remote laps therefore scope toward machine-verifiable done-checkboxes, and any hands-on check they'd need is deferred into `.apex/UAT-DEBT.md` rather than performed. Debt accumulated this way is what later triggers a local UAT-sweep lap.

What a project takes to verify by hand belongs to the project, not the lap: each declares a one-line `manual_surface` in `.apex/knowledge/` (e.g. *browser extension, must be side-loaded in Chrome on the desktop*) so frame reads the constraint instead of re-deriving it.

## Digest rule — nothing raw crosses the cockpit glass

Gyula never reviews a raw plan, diff, scout report, or verdict. Every artifact shown to him is a digest of at most `digest_max_lines` (default 15) with explicit decision points as AskUserQuestion options. He can always ask to expand — expansion requests are telemetry (they mean the digest failed).

**He reads the terminal, never the lap files.** BRIEF, SCOUT, PLAN and VERDICT exist for the agent across sessions; never point him at one. When something too long for the terminal truly needs him, write a separate file for a human reader and say why to open it.

**An instruction he must act on gets its own turn, before the trigger.** Before running anything he must answer a specific way (a PIN dialog to deny, a prompt to answer, a window to close), post that one instruction alone, ending "reply `ready`", and run the trigger only after his `ready`. Never bury it in a report, and never repeat it after the trigger has fired.

**Technical decisions stay in the cockpit.** Engineering choices — in-lap questions and issues alike — are made, recorded in the artifact (plan, verdict, issues), and surfaced as at most one plain-language line. Only four decisions reach Gyula: a suppression-shaped fix, a finding the cockpit disagrees with or cannot verify, abandoning the lap, and any `[outward]` step (its effect leaves the machine — confirmed on its own when it runs). Those are phrased as consequences, not mechanism — what the user would or wouldn't see, what evidence a guard would hide — one short question; load the `writing-standards` skill when the wording still needs technical context.
