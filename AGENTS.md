# DOX framework

## Core Contract

- Before editing anything in this folder, read this file and every child `AGENTS.md` on the path you will touch.
- After a meaningful change, update the closest owning `AGENTS.md`, keep Child DOX Index items fresh, and delete stale or contradictory text immediately.
- A child never weakens a parent rule; local docs add or narrow only.

## Project

Eggbot — the ledgered verifier: Minis meta-agent skill at `/var/minis/skills/eggbot/`. The wedge is conduct — delegated work behind a verification gate, every claim receipted; forge, distill and audit are the other modes, in `references/MODES.md`.

- Stack: Markdown skill + Python 3 (stdlib-only) scripts + YAML templates. No build step.
- Run / verify: `python3 scripts/eggbot_validate.py eggbot` → PASS; `sh tests/smoke.sh` → exit 0.
- Entry points: `SKILL.md` (operating manual), `references/` (depth), `templates/` (boilerplate), `agents/openai.yaml` (Codex interface metadata), `examples/` (worked transcripts).

## User Preferences

- Never overwrite, delete or modify existing skills, workspaces, memory or files without explicit approval.
- Artifacts are model-agnostic and carry no secrets (env vars by name only).
- Chat voice: terse, verdict first; mad-scientist flavour allowed in chat only, never inside artifacts.

## Child DOX Index

- `scripts/` — deterministic helpers (audit, scaffold, validate, clip, spellbook); exit-code and no-overwrite contracts live here.
- `tests/` — smoke suite for the scripts; hermetic, no network, run before hand-off.
