---
description: Log workflow friction in one line — zero discussion, back to work
argument-hint: "<what annoyed you, one line>"
allowed-tools: [Bash]
---

Run:

```bash
python "$HOME/.claude/apex/scripts/apex.py" flag --text "$ARGUMENTS"
```

Reply with ONE line confirming it's logged (e.g. `Flagged. 🏁`). No follow-up questions, no discussion, no suggestions — the whole point is that Gyula stays in flow. Flags get processed later in `/apex:pitstop`, never here. Then return to whatever was happening before.
