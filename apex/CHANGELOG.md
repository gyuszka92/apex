# APEX Changelog — pit-stop history

## Pit stop #1 — 2026-08-24

- PS-1: Fable gates dispatch via dedicated `apex-fable-gate` agent (full model ID pinned, probe-validated) with mandatory first-line identity check; unconfirmed identity = gate not run, loud stop with retry/downgrade options; ledger only after confirmed runs | files: agents/apex-fable-gate.md, commands/apex/{plan,check,pitstop}.md | expected: silent Sonnet fallback becomes a visible stop | verify-by: every risk ≥ 60 lap has confirmed ledger entries; no unverified-gate flags | status: open
- PS-2: Crew dispatch never trusts exit 0 — scout writes to SCOUT.tmp and renames only after non-empty/on-topic verification; build requires non-empty log AND new commits past git_base; one retry then loud fallback with auto-flag | files: commands/apex/{scout,build}.md | expected: no vanished-output silent data loss | verify-by: zero vanished-output flags; failures appear as auto-flags | status: open
- PS-3: Stop only at decision points — frame and scout auto-advance when nothing needs deciding; approval questions must follow a rendered digest (plan); every Next Up carries an explicit session line (stay / clear-first) | files: commands/apex/{frame,scout,plan,check,next}.md | expected: no empty stops, no unshown-artifact approvals, no session-handling guesswork | verify-by: no digest/session/pointless-stop flags; stages visibly chain | status: open

Deferred to next pit stop: BUILD mechanism-deviation must re-derive the old mechanism's guarantees; away-from-keyboard support (phone testing, early API-key capture at frame); lap telemetry uses wall-clock minutes (overnight gaps pollute lap cards) — switch to active-time.
