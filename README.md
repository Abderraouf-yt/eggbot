# Eggbot by Findiacs

**The meta-agent that forges skills and specialist sub-agents, distils styles into spells, and runs as a thin chief-of-staff over delegated work.**

Eggbot is an agent skill — Markdown plus stdlib-only Python — that builds other agent skills, then puts them to work behind a verification gate. Written for Minis (Android sandbox); the harness mapping for Claude Code / Codex / OpenCode / Zcode is in [`references/PORTABILITY.md`](references/PORTABILITY.md).

## Modes

| Call | What it does |
|---|---|
| `eggbot forge <idea>` | interview → design → scaffold → validate a new skill or specialist sub-agent |
| `eggbot distill <sample>` | clip / transcript / examples → a reusable spell |
| `eggbot conduct <goal>` | chief-of-staff: plan → delegate → verify → report |
| `eggbot audit` | read-only environment report |

## What's inside

- `SKILL.md` — the operating manual, the entry point
- `references/` — depth: creation playbook, design rubric, orchestration, spells, portability, bridges…
- `scripts/` — stdlib-only helpers: `eggbot_scaffold.py`, `eggbot_validate.py`, `eggbot_forge.py`, `eggbot_spells.py`, `eggbot_clip.py`, `eggbot_specialist.py`, `eggbot_watch.py`, `eggbot_inbox.py`, `eggbot_transcribe.py`, `eggbot_audit.py`
- `templates/` — SKILL.md, charter, receipts, routine, brief, register…
- `tests/smoke.sh` — hermetic smoke suite
- `AGENTS.md` / `CLAUDE.md` — DOX contract for agents working on the repo

## Install

Copy the folder into your harness's skills directory.

```sh
python3 scripts/eggbot_validate.py eggbot   # PASS
sh tests/smoke.sh                           # SMOKE PASS
```

## Design rule

Every artifact it forges states four fields, in order — **One job · Anti-jobs · Voice · Wake** — after Dr. Eggbot's `design-grok-bot` rubric (see [`references/DESIGN-RUBRIC.md`](references/DESIGN-RUBRIC.md)). No padding: no leftover tools, no "I can also help with…".

## License

MIT

FINDIACS — UN PRODUIT FINDIACS · GITHUB.COM/FINDIACS · v1.0.0
