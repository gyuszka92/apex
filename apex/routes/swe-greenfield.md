# Route: swe-greenfield

New project or new standalone component.

Stages: frame scout plan build check

## Scout (crew)
Worker prompt: research the 2–3 viable stack/library choices for the brief with tradeoffs, and the reference architecture for this kind of thing. Recommend one default. Output ≤ 2 pages. Skip this stage entirely when the stack is already decided in the brief.

## Plan (cockpit)
Greenfield plans set conventions instead of following them — name the conventions explicitly (structure, naming, error handling) so they compound into knowledge files. First lap of a project should deliver a walking skeleton, not a layer.

## Build
Default executor: **cockpit** for the first lap (conventions need judgment), **crew** afterwards once knowledge files exist and plans are tight.

## Check
No existing tests to lean on — the plan's Verification section must create its own (smoke run, minimal test). Risk ≥ 60 → Fable verdict.
