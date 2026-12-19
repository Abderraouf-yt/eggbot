---
name: {{name}}
description: "{{description}}"
---

# {{title}}

<!-- eggbot-scaffold: fill this in, then run `eggbot_validate.py {{name}}`. Keep the file ≤500 lines; depth goes to references/. -->

## One job

One sentence: what this skill does every time it loads.

## Anti-jobs

- What it never does, even if asked. Adjacent work goes to a different skill.
- Not for: the nearest sibling skill: `{{sibling}}`.

## Voice

A few words: the register it writes in (e.g. "terse, verdict first", "patient teacher").

## Wake

- On demand: the trigger phrases and situations that load this skill.
- Routine: the schedule it runs on, or "none — on demand only".

## Workflow

1. Step one — the first action, with the exact command or path.
2. Step two.
3. Step three.

## Rules and limits

- What it must never do.
- Paths it may write to (absolute), and paths it must not touch.

## Verification

How to prove the job succeeded: the command, file check or inspection that counts as evidence.

## References

- List `references/`, `scripts/`, `templates/` files here once they exist; delete this placeholder list if none.

_Scaffolded by eggbot on {{date}}._
