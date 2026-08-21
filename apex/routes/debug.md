# Route: debug

Diagnosing why running code misbehaves.

Stages: frame scout build check

## Frame notes
BRIEF.md must contain: observed behavior, expected behavior, reproduction steps (or "cannot reproduce yet" — then reproduction IS the first goal). Risk score here reflects the fix, not the bug.

## Scout (crew)
Worker prompt: gather evidence, don't theorize — the exact code paths involved, recent changes to them (git log), similar past bugs in `.apex/knowledge/`. Output: evidence file, ≤ 2 pages.

## Build (cockpit — debugging is judgment work)
Gyula's debugging discipline applies verbatim: before explaining WHY code misbehaves, prove the suspected path executes and with what input (unconditional marker at entry). Hypothesis loop: form → test with evidence → confirm or kill. **After two killed hypotheses, escalate to Fable** (job: debug) with the evidence file — that's the doctrine's escalation point, don't grind past it. Fix with atomic commit once root cause is proven.

## Check
The reproduction from BRIEF.md must now pass — that's the non-negotiable must-have. Add a regression test when the project has a test suite. Fable verdict only if the fix itself scores ≥ 60.
