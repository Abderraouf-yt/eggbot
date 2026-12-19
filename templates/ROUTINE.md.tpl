# Routine: {{name}}

**Owner:** {{agent or eggbot}}
**Created:** {{date}} · **Status:** draft | active | paused

## Trigger

| Trigger | Value |
|---|---|
| schedule | `minis-scheduled create --time HH:MM --repeat daily\|weekdays --…` |
| on-completion | `minis-scheduled create --trigger on-completion --of <taskId>` |
| poll-watch | schedule + state-file diff (Minis has no inbound webhooks) — recipe below |

Minis has no event triggers (no Slack/Gmail/GitHub webhooks). The closest equivalent is a
**polling watch**: a scheduled command that fetches current items, compares them with a durable
state file, prints only what is new, and updates the state file.

## What runs

Prefill command (step 1 — its output lands before the prompt):

```sh
<exact command: fetch → diff against state → print only new items → update state>
```

Prompt:

> <what to do with the output; read-only vs allowed writes; what to propose>

## State

- State file (durable — NOT `/var/minis/workspace/`): `/var/minis/shared/agents/<owner>/state/<name>.json`
- First run records the baseline; later runs print only items newer than the baseline.

## Boundaries

- May: <read / draft / propose>
- Must park for the user: send · spend · publish · delete

## Verification

- `minis-scheduled list` shows the task; a manual `minis-scheduled run --id <id>` produces the expected output.
- The state file exists and changes after a run with new items.

_Created by eggbot on {{date}}._
