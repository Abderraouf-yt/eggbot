# PORTABILITY — Eggbot across agent harnesses

What works everywhere as-is, what is Minis-only, and the tool → tool replacement.

## Read this first — agent on a non-Minis harness

If you are an agent loading this skill outside Minis (Claude Code, Codex CLI, OpenCode, Zcode, Claude Desktop, ChatGPT): read this file, then replace every Minis-only name in `SKILL.md` with your own harness's tool.

| This file says | You use |
|---|---|
| `subagent_task` | your sub-agent / task tool |
| `minis-config` (the roster) | your agent files or registry |
| `minis-scheduled` (routines) | cron / your scheduler |
| `minis-mcp-cli` | your MCP config (`claude mcp add`, `config.toml` [mcp], …) |
| `user_ask` | your ask-the-user tool, or ask in plain text |
| `/var/minis/...` paths | your skill / project folders |

If a Minis tool is not there, do not call it — use your equivalent and say which one you used.

## Portable core (no Minis tool required)

- `SKILL.md` + `references/*.md` + `templates/*.md` — the knowledge (conduct, forge, distill, audit, charters, receipts, routines).
- Python scripts, stdlib only: `eggbot_scaffold.py`, `eggbot_validate.py`, `eggbot_forge.py`, `eggbot_spells.py`, `eggbot_clip.py`, `eggbot_specialist.py`, `eggbot_watch.py`, `eggbot_inbox.py`, `eggbot_transcribe.py`, `eggbot_audit.py` (the audit drops to empty sections when `minis-*` CLIs are absent).
- `agents/openai.yaml` — the Codex interface block (already written).
- Standard skill folders: `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, `.agents/skills/`.

Optional non-stdlib dependencies: `yt-dlp` (clip; watch does not need it), a Cloudflare token (transcribe), a GitHub token in an env var (watch; inbox uses a plain HTTP key). The three network scripts (`eggbot_watch.py`, `eggbot_inbox.py`, `eggbot_transcribe.py`) also need `EGGBOT_ALLOW_NETWORK=1`.

## Minis couplings → harness replacements

| Eggbot capability | Minis (this skill) | Claude Code | Codex CLI | OpenCode / Zcode | Generic |
|---|---|---|---|---|---|
| Delegate to a specialist | `subagent_task` | Task tool / `~/.claude/agents/*.md` | no sub-agents → run `codex exec` in a subprocess | task tool | spawn an LLM CLI |
| Specialist roster | `minis-config get/add subagents` | agent files + charters | prompts / charters | agent config | a YAML registry in the repo |
| Scheduled routines | `minis-scheduled` | cron / launchd / GitHub Actions | same | same | cron |
| MCP tools | `minis-mcp-cli` | `claude mcp add` / `.mcp.json` | `config.toml` [mcp] | MCP config | MCP spec |
| Write confirmation | the app confirmation sheet | — (no broker) → ask the human | — | — | a `user_ask`-like prompt |
| Shared memory | `/var/minis/memory/GLOBAL.md` | `AGENTS.md` / `CLAUDE.md` | `AGENTS.md` | `AGENTS.md` | `AGENTS.md` |
| Charters / receipts / routines | `templates/*` | same templates | same | same | same |

## Port in 3 steps

1. Copy the skill folder into the harness's skills folder.
2. Replace the Minis-only calls in `SKILL.md` per the table above (or stay in "advisory" mode: forge + distill + templates work without any orchestration).
3. Keep the scripts (stdlib); check: `python3 scripts/eggbot_validate.py eggbot` → PASS, `sh tests/smoke.sh` → SMOKE PASS (the `--help` tests are enough outside Minis).

## Works everywhere untouched

Forge (scaffold + validate + templates), Distill (clip/spellbook), charters + receipts + routines (documents), `eggbot_watch.py` + `eggbot_inbox.py` (HTTP) + `eggbot_transcribe.py` (Cloudflare), `eggbot_specialist.py` (files).

## Couplings to edit when porting

- `SKILL.md` names `subagent_task`, `minis-config`, `minis-scheduled`, `minis-mcp-cli`, `user_ask`, `read_image`, `browser_use`.
- The 6 charters name `subagent_task(agent=…)` in their routines → swap for the harness's name.
- `eggbot_audit.py`: the MCP / subagent / scheduled sections need the Minis CLIs; the rest (skills, charters, spells, mirror, git) is generic.
