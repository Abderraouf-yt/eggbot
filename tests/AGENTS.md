# tests/

## Purpose

Smoke tests for every Eggbot script: syntax, validator, scaffold (interface/spell/workspace), collision refusal, validator negative case, clip VTT parse, spellbook ledger, audit JSON.

## Ownership

Parent: `../AGENTS.md`. Covers `tests/` only.

## Local Contracts

- `smoke.sh` must be runnable from anywhere: `sh /var/minis/skills/eggbot/tests/smoke.sh`.
- Hermetic: fixtures and outputs live in `mktemp -d` and are removed by trap; no writes to `/var/minis/skills` or `/var/minis/shared`.
- No network dependencies. No assertions on volatile counts beyond `> 0`.
- A failing smoke test blocks hand-off; fix the script, not the test.

## Work Guidance

- Add a case whenever a script gains an exit-code contract or a parser.
- Keep the full run under ~30 s.

## Verification

- `sh tests/smoke.sh` → ends with `SMOKE PASS`, exit 0.

## Child DOX Index

(none yet)
