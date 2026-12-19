# PORTABILITY — Eggbot across AI harness tools

Ce qui marche partout tel quel, ce qui est Minis-only, et le remplacement outil→outil.

## Cœur portable (aucun outil Minis requis)

- `SKILL.md` + `references/*.md` + `templates/*.md` — la connaissance (Forge, Distill, Conduct, Audit, chartes, reçus, routines).
- Scripts Python **stdlib seul** : `eggbot_scaffold.py`, `eggbot_validate.py`, `eggbot_spells.py`, `eggbot_clip.py`,
  `eggbot_specialist.py`, `eggbot_watch.py`, `eggbot_inbox.py`, `eggbot_transcribe.py`, `eggbot_audit.py` (l'audit retombe
  sur des sections vides si `minis-*` est absent).
- `agents/openai.yaml` — bloc interface Codex (déjà écrit).
- Dossiers skills standards : `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, `.agents/skills/`.

Dépendances optionnelles (hors stdlib) : `yt-dlp` (clip / watch n'en a pas besoin), `CLOUDFLARE_API_TOKEN`
(transcribe), token GitHub dans une env var (watch, inbox non — simple HTTP).

## Couplages Minis → remplacements par harness

| Capacité Eggbot | Minis (ce skill) | Claude Code | Codex CLI | OpenCode / Zcode | Générique |
|---|---|---|---|---|---|
| Déléguer à un spécialiste | `subagent_task` | Task tool / `~/.claude/agents/*.md` | pas de sub-agents → lancer `codex exec` en sous-processus | task tool | spawn CLI LLM |
| Roster de spécialistes | `minis-config get/add subagents` | fichiers agents + charters | prompts / charters | config agents | registre YAML dans le repo |
| Tâches planifiées | `minis-scheduled` | cron / launchd / GitHub Actions | idem | idem | cron |
| Outils MCP | `minis-mcp-cli` | `claude mcp add` / `.mcp.json` | `config.toml` [mcp] | config MCP | spec MCP |
| Confirmation d'écriture | feuille de confirmation app | — (pas de broker) → demander à l'humain | — | — | `user_ask`-like |
| Mémoire partagée | `/var/minis/memory/GLOBAL.md` | `AGENTS.md` / `CLAUDE.md` | `AGENTS.md` | `AGENTS.md` | `AGENTS.md` |
| Chartes / reçus / routines | `templates/*` | mêmes templates | idem | idem | idem |

## Porter en 3 étapes

1. Copier le dossier du skill dans le dossier skills du harness.
2. Remplacer les appels Minis-only de `SKILL.md` selon le tableau (ou garder le mode « advisory » :
   Forge + Distill + templates marchent sans orchestration).
3. Garder les scripts (stdlib) ; vérifier : `python3 scripts/eggbot_validate.py eggbot` → PASS,
   `sh tests/smoke.sh` → SMOKE PASS (les tests `--help` suffisent hors Minis).

## Ce qui marche partout sans retouche

Forge (scaffold + validate + templates), Distill (clip/spellbook), chartes + reçus + routines (documents),
`eggbot_watch.py` + `eggbot_inbox.py` (HTTP) + `eggbot_transcribe.py` (Cloudflare), `eggbot_specialist.py` (fichiers).

## Couplages à éditer au portage

- `SKILL.md` cite `subagent_task`, `minis-config`, `minis-scheduled`, `minis-mcp-cli`, `user_ask`, `read_image`, `browser_use`.
- Les 6 chartes citent `subagent_task(agent=…)` dans « Routines » → remplacer par le nom du harness.
- `eggbot_audit.py` : les sections MCP/subagents planifiés nécessitent les CLI Minis ; le reste (skills, charters, spells, mirror, git) est générique.
