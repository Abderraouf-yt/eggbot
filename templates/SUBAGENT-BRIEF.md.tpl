# Brief: <short task name>

**Goal.** One sentence — the outcome, not the activity.

**Context.** Absolute paths and facts the specialist cannot see from its own session. What exists, what was already tried, what "done" looks like. (Raw excerpts can go in the `context` param instead.)

**Constraints.**
- Read-only unless stated otherwise. Do NOT modify, delete, rename or overwrite anything outside: `<allowed path>`.
- No network installs (`apk add`, `pip install`), no git pushes, no writes to `/var/minis/skills/` or `/var/minis/memory/`.
- Do the task; do not "improve" unrelated files or add features.
- Do not touch secrets; reference environment variables by name only.

**Deliverable.**
- Exact format (file to write at an absolute path, report to return, table columns…).
- Where to write it (e.g. `/var/minis/workspace/<run>/result.md` — scratch) and what to return inline (≤15 lines).

**Verification.**
- The command or inspection that proves the result: `<exact command>` — include its output in your report.
- If you could not verify it, say so explicitly rather than marking it done.

**Report back.** Short: verdict first, then evidence (command output excerpt), then anything left unverified or blocked.
