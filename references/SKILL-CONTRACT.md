# SKILL-CONTRACT — how a skill must be shaped for Minis

The rules every skill Eggbot produces must satisfy. `scripts/eggbot_validate.py` checks this list mechanically.

## Folder anatomy

```
/var/minis/skills/<name>/
├── SKILL.md          # required — frontmatter + instructions, ≤500 lines
├── references/       # optional — depth documents, loaded only when pointed to
├── scripts/          # optional — deterministic code, tested before shipping
├── templates/        # optional — boilerplate copied/adapted during work
├── assets/           # optional — files used in output (icons, fonts, data)
└── examples/         # optional — worked transcripts / before-after samples
```

One level deep: SKILL.md points at `references/X.md`; reference files don't chain to other reference files.

## Frontmatter — the part that breaks silently

Minis parses `name:` and a **single-line** `description:` between `---` lines. Everything else is ignored or breaks parsing.

```yaml
---
name: lowercase-kebab-name
description: "What it does and WHEN to use it — one physical line, ≤1024 chars, includes the trigger phrases users actually say."
---
```

Hard rules:
- `name`: lowercase kebab, matches the folder name, ≤28 chars.
- `description`: ONE physical line. Multi-line YAML (`description: >` or `|`) **breaks the Minis parser** → the skill may not load. ≤1024 chars (aim 200–500). Written as: action + "Use when …" with the phrases a user would type.
- Never use `disable-model-invocation:`, `hooks:`, `argument-hint:` — not supported in Minis; they are noise or breakage.
- No other keys. No empty values. Quote the description if it contains `: ` or `#`.

## Body rules

- `SKILL.md` ≤500 lines total (hard cap; validator fails above it). Depth belongs in `references/`.
- Lead with what the skill is and its non-negotiables, then the workflow steps in the order an agent actually performs them.
- Imperative, second person ("run", "check", "never"). No history essays, no persuasion.
- Every path either absolute (`/var/minis/…`) or relative to the skill dir (`scripts/foo.py`), and it must exist in the folder.
- Scripts: shebang, `chmod +x`, deterministic, no secrets, work on Alpine BusyBox ash and Python 3, tested at least once on a fixture before delivery.
- Output/verification: say exactly how to prove the job succeeded (command, file check, screenshot). A skill without an acceptance check is unfinished.
- Model-agnostic: describe capabilities and tools, never model names or provider quirks. If a tool differs between harnesses (e.g. `subagent_task` in Minis vs `Agent` in Claude Code), write the Minis tool and add a one-line fallback note.
- No secrets — reference environment variables by name only. No personal data baked in.
- Self-documenting: a future agent reading only SKILL.md knows when to load the skill, what to do, what to read next, and what not to do.

## Description anti-patterns

| Bad | Why | Fix |
|---|---|---|
| `description: >` block | breaks Minis parsing | one quoted line |
| "A useful skill for invoices" | no trigger | "Chase overdue invoices… Use when the user mentions unpaid bills, relances or overdue clients." |
| >1024 chars | rejected / truncated | compress to action + triggers |
| Names a model ("runs on GPT-4") | not model-agnostic | state the capability instead |

## Optional interface metadata — `agents/openai.yaml`

OpenAI Codex reads an optional `agents/openai.yaml` beside SKILL.md for UI metadata (the grilling / grill-me / humanizer / investigate-first … pack in this roster carries it). Eggbot's scaffold writes one by default from `--title` / `--desc`; `--no-interface` skips it; `--manual-only` adds `policy.allow_implicit_invocation: false` for skills that must only be invoked explicitly (interview-style skills).

```yaml
interface:
  display_name: "Invoice Chaser"                 # ≤64 chars
  short_description: "What it does, one line"    # ≤1024 chars
  default_prompt: "Use $invoice-chaser to …"     # ≤1024 chars, $skill-name convention
  # optional: icon_small / icon_large (paths relative to the skill dir), brand_color
policy:
  allow_implicit_invocation: true                # false = explicit invocation only
```

- Only three top-level sections exist: `interface`, `dependencies`, `policy` — all optional.
- Keep `short_description` and `default_prompt` coherent with the SKILL.md description; if you edit one, edit the other in the same run.
- The validator checks this file whenever it exists: YAML parses, field lengths, icon paths, `brand_color` shape, policy boolean.

## Collision policy (checked before any scaffold)

1. Search the roster by keyword (`eggbot_audit.py <keyword>`), read the top matches.
2. If an existing skill covers ≥60% of the job → propose extending it (exact patch, user approval, smallest edit) instead of creating.
3. Distinct trigger AND distinct workflow → new skill. Near-duplicate variant → new name with `-v2`/role suffix and a line in its description explaining the difference.
4. Never edit an existing skill's files to "make room" for a new one.

## Validation gate

```sh
python3 /var/minis/skills/eggbot/scripts/eggbot_validate.py <name>
```

Checks: SKILL.md exists · frontmatter closed · `name` matches folder · `description` single-line and ≤1024 · forbidden keys absent · ≤500 lines · referenced local files exist · no unresolved `TODO` / `{{placeholders}}` · `agents/openai.yaml` valid when present. Exit 0 = PASS. A skill ships only after PASS.

When eggbot's own scripts change, also run the hermetic suite: `sh /var/minis/skills/eggbot/tests/smoke.sh` → `SMOKE PASS`.
