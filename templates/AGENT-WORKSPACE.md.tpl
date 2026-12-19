# {{title}} — agent workspace

Workspace for the **{{name}}** agent, created by Eggbot on {{date}}.

## What lives here

| File | Purpose |
|---|---|
| `README.md` | this file — scope, rules, pointers |
| `state.md` | running state / decisions / last run notes (create when the agent keeps state) |

## Scope

- Job: <one sentence>
- Trigger: <how it is invoked>
- Allowed to write: this folder only (`/var/minis/shared/agents/{{name}}/`)
- Must never: touch existing skills, memory, mounts or other projects

## Related

- Skill: `/var/minis/skills/{{name}}/SKILL.md` (if forged as a skill)
- Sub-agent registration: `minis-config get subagents` (if registered)

_Durable folder — not evicted like `/var/minis/workspace/`._
