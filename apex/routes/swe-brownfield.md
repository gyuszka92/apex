# Route: swe-brownfield

Feature or fix in an existing codebase.

Stages: frame scout plan build check

## Scout (crew)
Worker prompt: read BRIEF.md, then map ONLY what this lap touches — relevant files with paths and their roles, existing patterns/conventions to follow, integration points, landmines (fragile areas, hidden coupling). Check `.apex/knowledge/` first and don't re-derive what it already covers. Output: a relevance map ≤ 2 pages. Not an audit — a map.

## Plan (cockpit)
Ground every Changes item in real file paths from SCOUT.md. Respect existing conventions over ideal ones. Verification must include the project's own test/lint commands.

## Build
Default executor: **crew** if the plan passes the specificity test (executor needs zero clarifying questions), otherwise **cockpit**. Atomic commit per Changes item.

## Check
Diff base: `git_base` from lap.json. Pre-filter with project tests + lint before any AI review. Risk ≥ 60 → Fable verdict.
