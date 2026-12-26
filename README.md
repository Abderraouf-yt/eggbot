# Eggbot by Findiacs

**The ledgered verifier — a meta-agent that conducts work through specialists, checks every claim, receipts it, and keeps the ledger that promotes skills by use.**

Eggbot is an agent skill — Markdown plus stdlib-only Python — that puts delegated work behind a verification gate and records what was actually verified. Written for Minis (Android sandbox); the harness mapping for Claude Code / Codex / OpenCode / Zcode is in [`references/PORTABILITY.md`](references/PORTABILITY.md). A nod to Dr. Eggbot (Lauren Tan / @poteto), the bot that designs bots — this is an independent implementation.

## The wedge — conduct

`eggbot conduct <goal>` → plan → brief → dispatch specialists → verification gate → receipts.

## Other modes

The other three modes live in [`references/MODES.md`](references/MODES.md):

| Call | What it does |
|---|---|
| `eggbot forge <idea>` | interview → design → scaffold → validate a new skill or specialist sub-agent |
| `eggbot distill <sample>` | clip / transcript / examples → a reusable spell |
| `eggbot audit` | read-only environment report |

## What's inside

- `SKILL.md` — the operating manual: the wedge (conduct) first, pointers to the rest
- `references/` — depth: `MODES.md` (forge · distill · audit), creation playbook, design rubric, orchestration, spells, portability, bridges…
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

## Evidence

One blind paired eval (2026-12-20): 3 real delegated reports — a gap-closure verification, an AI Vault content diff, a business-mount inventory — delivered without the gate (relay) vs with it (receipts). A fresh Verifier sub-agent scored the six documents blind on five binary criteria: claim–check pairing, evidence quoted, unverified flagged, skipped-with-reason, verdict first.

| Pair | before | after |
|---|---:|---:|
| gap verification | 0/5 | 5/5 |
| AI Vault diff | 0/5 | 5/5 |
| mount inventory | 0/5 | 5/5 |

**Totals: 0/15 → 15/15.** One scorer, one run — a smoke gate, not a benchmark.

## License

MIT

FINDIACS — UN PRODUIT FINDIACS · GITHUB.COM/FINDIACS · v1.0.0
