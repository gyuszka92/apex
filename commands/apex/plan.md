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
   ## Gyula's inputs — anything only he can supply (keys, live accounts, real data),
                       each scheduled before BUILD or after it, never inside it;
                       "none" when none; a step he runs carries the literal
                       command, its shell and whether it needs elevation,
                       quoted from where it is defined (script header,
                       README) — never a description of it; any step whose effect leaves the
                       machine (invite, message, publish, share, pay, remote
                       delete) is tagged [outward] with its exact effect and
                       recipients — and so is any command that would change
                       a shared host (shared server, shared DB) if approved;
                       a step that has him retype values already on the
                       machine is a script in Changes instead; a click step
                       left names each field as read from the installed app
                       or its docs, or marks it [label unverified]
   ## Verification   — exact commands/actions that prove it works
   ## Must-Haves     — checkboxes; outcome-framed, from the brief's definition of done
   ```
   **No test depends on Gyula denying.** A deny or cancel test (PIN dialog, confirm prompt) runs against the test host, or uses a command that stays harmless if he approves it; the plan states the expected result for both answers.

   **External APIs: probe, never assume permissions.** Every endpoint family the plan relies on gets one real call, its result quoted in Context — or that probe is the first Verification command and the plan says what changes if it fails. A token's scope (guest, read-only, plan tier) is a fact to measure, not infer.

   Specificity test: could a competent executor with no other context start immediately? If not, tighten. Note at the top whether the plan is tight enough for the crew to execute (`Executor: crew` or `Executor: cockpit`) — a tight plan saves Claude quota.

3. **If risk ≥ `fable_audit_threshold`**: spawn the gate — Agent (subagent_type: **apex-fable-gate**) with BRIEF + SCOUT + PLAN and this charge: "Audit this plan goal-backward. Find: must-haves the changes can't deliver, wrong assumptions about the codebase/approach, a materially cheaper path. Verdict + top findings only, ≤ 1 page. Do not rewrite the plan."
   - **Identity check:** the gate's first line must read `MODEL: claude-fable-…` — the id has to *start* with `claude-fable-`, so any Fable release passes (the agent tracks the `fable` alias). Anything else (or no identity line) = the audit did NOT run. Say so loudly and ask: retry the gate / proceed with an explicitly sub-billed audit (does not count as a Fable gate) / proceed unaudited. Never continue silently.
   - Apply findings that are clearly right; carry disputed ones into the digest.
   - Only after a confirmed Fable run, log honestly: `apex.py fable --job plan-audit --outcome <decisive|confirming|wasted> --note "<what it found>"` (decisive = the plan changed because of it).

4. **No plan approval question.** The plan is a technical artifact, and technical decisions stay in the cockpit (doctrine.md). Gyula is never asked to approve or adjust a plan. Post at most 5 plain-language lines: what will change on his machine and servers, what he will have to do and roughly how long it takes. No file names, no change numbers. Never point him at the plan file. Ask him something only for one of the doctrine's four decisions (a suppression-shaped fix, a finding the cockpit disagrees with or cannot verify, abandoning the lap, an `[outward]` step). Ask it as one consequence-framed question, and leave the answer box out of the message that explains it. `[outward]` steps are confirmed when they run, not at plan time.

5. Once the plan is final (audit findings applied): `python "$HOME/.claude/apex/scripts/apex.py" stage --name plan`

</process>

End with the Next Up block → `/apex:build`, session line always explicit: `/clear` first — PLAN.md carries everything forward.
