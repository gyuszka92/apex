---
description: The router — where am I, what do I run next
allowed-tools: [Read, Bash, Glob]
---

<objective>
Tell Gyula exactly where he is and what to run, so the process never has to live in his head.
</objective>

<process>

1. `python "$HOME/.claude/apex/scripts/apex.py" status`

2. **No active lap:** show unprocessed flag count and last lap outcome if any — reading the last lap's `CLOSED.md` when present, which records a decision taken outside check. Next Up → `/apex:frame`; if flags ≥ 5, lead with `/apex:pitstop` instead. **Never suggest what the next lap should be about**, least of all finishing the last one — frame picks the topic, and offers the top of `.apex/ideas.md` first.

   With or without an active lap, show the project's `milestone:` line from `.apex/project.md` when present — a reminder of how far the goal is, never a topic suggestion.

3. **Active lap:** read its `lap.json` and route file. The route file's `Stages:` line minus `stages` already done in lap.json = what's next (respecting the brief's route plan — e.g. plan skipped for risk < 30). Show a one-line status: lap title, route, risk, stages done → stage next.

4. If the state looks inconsistent (stage marked done but its artifact missing), say what's missing and recommend re-running that stage — never silently repair.

</process>

End with the standard Next Up block: the exact `/apex:<stage>` command, one line on what it does for this lap, and an **explicit session line — either "stay in this session" or "`/clear` first" — never silent.** (Fresh sessions before build and check; everything else stays.)
