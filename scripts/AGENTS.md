# scripts/

## Purpose

Deterministic Python 3 helpers for the Eggbot skill: environment audit, skill scaffolding, validation, clip ingest, spellbook accounting.

## Ownership

Parent: `../AGENTS.md`. This file covers `scripts/` only.

## Local Contracts

- Every script: `#!/usr/bin/env python3`, executable, stdlib imports only (PyYAML optional with graceful skip).
- Never overwrite: `eggbot_scaffold.py` exits 2 when the target skill/workspace exists; spellbook only appends.
- Exit codes are API: `0` ok · `1` usage/validation failure · `2` refused (exists / bad input) · `3` unavailable (no captions, no speech model).
- Read-only by default: `eggbot_audit.py` never writes; it never prints env values, tokens or keys.
- Durable writes only into: new dirs under `/var/minis/skills/`, `/var/minis/shared/spells/`, `/var/minis/workspace/` (scratch).
- Do not batch parallel edits to the same file (an earlier race corrupted a script) — edit sequentially.

## Work Guidance

- Change a script together with `references/SKILL-CONTRACT.md` and the scripts index in `SKILL.md`.
- Keep usage examples in the module docstring current; they are the quickest reference for other agents.

## Verification

- `python3 scripts/eggbot_validate.py eggbot` → PASS.
- `sh tests/smoke.sh` → exit 0 (runs every script against fixtures).

## Child DOX Index

(none yet)
