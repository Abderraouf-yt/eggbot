# Register as a named sub-agent — exact command template (Minis)

Use only when the user asked for a registered specialist. Every `minis-config` write pops the app's confirmation sheet.
Limits: **name ≤40 chars · description ≤200 chars · instructions ≤4000 chars · roster max 10** (1 built-in + up to 9 custom).

Write the charter first: `/var/minis/shared/agents/<slug>/charter.md` from `templates/CHARTER.md.tpl` (owns · checks · stops · trust ladder) — its first three sections become the core of `instructions`.

## 1. Create the entry

```sh
minis-config add subagents '{"name":"Invoice Auditor","description":"Checks invoice CSV totals against line items and flags mismatches. Use for any invoice-reconciliation task."}'
```

The id is in the response under `applied[0].new` (a UUID). If you lose it: `minis-config get subagents`.

Tip (tested 2026-12-18): `minis-config add subagents --file payload.json` accepts `name`, `description` **and** `instructions` in one payload — one confirmation instead of add-then-set. Use `--caption "…"` to label the confirm dialog.

`name` is what you pass as `agent:` to `subagent_task` later; `description` is the selection text the assistant reads (≤200 chars, say *what + when*).

## 2. Write its standing instructions (from a file — quotes/newlines safe)

The `--file` variant expects a JSON string, so wrap the text file as JSON first:

```sh
python3 -c 'import json,sys; open("/tmp/eggbot-instructions.json","w").write(json.dumps(open(sys.argv[1]).read()))' /path/to/instructions.txt
minis-config set subagents.<id>.instructions --file /tmp/eggbot-instructions.json
```

## 3. Optional fields

```sh
minis-config set subagents.<id>.model_group ''     # '' = Auto (otherwise a group name/id)
minis-config set subagents.<id>.thinking low       # low|medium|high|xhigh|max|ultra, or '' to unset
```

## 4. Verify + relay

```sh
minis-config get subagents     # entry present, fields look right
```

Relay the `user_message` returned by each write (how to review / revert in Logs → Config Changes).
Exit codes: 124 = confirmation timed out, 125 = user rejected, 126 = permission denied — in all three **nothing changed**; report it, do not silently retry.

After approval the specialist is selectable by name: `subagent_task(agent="Invoice Auditor", task="…", context="…")`.

## What goes in `instructions` (≤4000 chars)

Standing rules only — the job-specific part arrives in the `task` brief. Good skeleton:

```
Role: <one sentence — what this specialist is for>.

Non-destructive defaults: read-only unless the brief explicitly allows writes.
Never modify, delete or rename anything outside the paths named in the brief.
No installs, no git pushes, no secrets; reference env vars by name only.

Process:
1. <step>
2. <step>

Charter + memory: read /var/minis/shared/agents/<slug>/charter.md at the start of every run. Append a dated lesson to /var/minis/shared/agents/<slug>/memory.md only when the brief allows writes to that file.

Report: verdict first, then evidence (command output), then anything unverified or blocked.
Never: <hard bans>.
```

Note: the built-in General Sub Agent's instructions are NOT prepended to custom agents — a custom agent's `instructions` are the only standing rules it gets.
