---
description: PLAN stage — write the plan-as-prompt; Fable audits when risk demands it
allowed-tools: [Read, Write, Bash, Glob, Grep, Agent, AskUserQuestion]
---

<objective>
Produce `<lap_dir>/PLAN.md` — an executable prompt tight enough that the executor needs zero clarifying questions. Fable audits it when risk ≥ threshold.
</objective>

<process>

1. `python "$HOME/.claude/apex/scripts/apex.py" status` — lap dir, risk, thresholds. Read `BRIEF.md`, `SCOUT.md` (if present), relevant `.apex/knowledge/` files, and the route file's Plan section.

2. Write `PLAN.md` in pure markdown:
   ```
   # Plan: <title>
   ## Context        — why this exists, approach chosen, key facts from scout
   ## Changes        — numbered items; each names files and describes the change
                       specifically enough to implement without questions
   ## Verification   — exact commands/actions that prove it works
   ## Must-Haves     — checkboxes; outcome-framed, from the brief's definition of done
   ```
   Specificity test: could a competent executor with no other context start immediately? If not, tighten. Note at the top whether the plan is tight enough for the crew to execute (`Executor: crew` or `Executor: cockpit`) — a tight plan saves Claude quota.

3. **If risk ≥ `fable_audit_threshold`**: spawn a Fable audit — Agent (general-purpose, model: fable, synchronous) with BRIEF + SCOUT + PLAN and this charge: "Audit this plan goal-backward. Find: must-haves the changes can't deliver, wrong assumptions about the codebase/approach, a materially cheaper path. Verdict + top findings only, ≤ 1 page. Do not rewrite the plan."
   - Apply findings that are clearly right; carry disputed ones into the digest.
   - Log honestly: `apex.py fable --job plan-audit --outcome <decisive|confirming|wasted> --note "<what it found>"` (decisive = the plan changed because of it).

4. Digest to ≤ 15 lines: what gets built (per Changes item, one line each), executor choice, audit verdict if any. AskUserQuestion: Approve / Adjust. Expansion request → show full plan + `apex.py flag --text "digest expanded: plan"`.

5. On approval: `python "$HOME/.claude/apex/scripts/apex.py" stage --name plan`

</process>

End with the Next Up block → `/apex:build`. Recommend starting build in a fresh session (`/clear` first) when this conversation is already heavy — the plan file carries everything forward.
