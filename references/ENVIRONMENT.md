# Environment — how to see the box before touching it

Eggbot's rule zero: **look before you build**. This file is the reference behind SKILL.md's "Environment snapshot". Re-run the audit rather than trusting these numbers if the session is old or anything changed.

## Run the audit

```sh
python3 /var/minis/skills/eggbot/scripts/eggbot_audit.py            # human report
python3 /var/minis/skills/eggbot/scripts/eggbot_audit.py invoice    # + skills matching "invoice"
python3 /var/minis/skills/eggbot/scripts/eggbot_audit.py --json     # machine-readable
```

Read-only by construction: it only lists directories, reads SKILL.md files, and calls read subcommands (`minis-mcp-cli list`, `minis-config get subagents`, `minis-model-use list`, `minis-scheduled list`). It never prints env values, tokens or keys.

## What it reports (snapshot 2026-12-18)

| Probe | Where | Snapshot |
|---|---|---|
| Skills | `/var/minis/skills/*/SKILL.md` | 110 skills at last audit (count drifts — audit reports live count; incl. eggbot, xqc-slop-prompting; 3 moved to quarantine 2026-12-18: findiacs-design, incident-design, skillui) |
| Coding-agent mirror | `/root/.agents/skills/` | partial mirror, synced by `shared/tools/sync-skills.sh`; eggbot mirrored 2026-12-18 (+ `~/.claude/skills/eggbot`, `~/.zcode/skills/eggbot` symlinks) |
| Scratch | `/var/minis/workspace/` | scratch only — evicted between sessions (currently `eggbot-clip/`) |
| Shared durable | `/var/minis/shared/` | dirs: agents, ai-vault-git, ai-vault-repo, brand, dox, gmail-audit, herenow-export, knowledge, perplexity-web-mcp-main, private, projects, research, sites, skills-quarantine, spells, tools, watches (+ main.tar.gz). Cleanup 2026-12-20 removed canvas-fonts (exact dup of the canvas-design skill copy), office-schemas (exact dup of docx/pptx/xlsx `scripts/office/`), agents-sdk-sample; `skillui-test/` skeleton stays — 2 esbuild binaries PRoot cannot delete |
| Memory | `/var/minis/memory/` | GLOBAL.md, SOUL.md, daily logs, archive/, GITHUB_ACCOUNTS.md |
| Mounts | `/var/minis/mounts/` | Business-ideas&systems-cluttered, Obsidian_vault, OpenMinis-workspace |
| MCP | `minis-mcp-cli list` | got-mcp, google-workspace, cloudflare, cloudflare-docs, stitch, context7, github (fixed 2026-12-18: v2.4.1 binary at `shared/tools/github-mcp/`, 47 tools) |
| Sub-agents | `minis-config get subagents` | 7/10 — General Sub Agent (built-in) + Verifier, Researcher, Builder, Content Drafter, Outreach Drafter, Finance Reconciler; charters + memory in `shared/agents/<slug>/` |
| Scheduled | `minis-scheduled list` | 5 — active: nightly spell pass (22:00 daily), watch got-mcp issues (weekdays 09:00), weekly summary (Sun 18:00), inbox poll (weekdays 09:05); disabled: old ayt.qzz.io verify task |
| Clip tooling | `which yt-dlp ffmpeg` | yt-dlp 2026.12.12 via pip (`/usr/bin/yt-dlp`); ffmpeg 9.1 IS present (`/usr/bin/ffmpeg`) |
| Models (invocable) | `minis-model-use list` | 1 model (DeepSeek V4.1 Flash free — ToukenRouter) |
| Device CLIs | `/usr/local/bin/android-*` | 15 tools |

## Durable vs evicted — where Eggbot may write

- **New skill / agent:** `/var/minis/skills/<new-name>/` — never an existing folder.
- **Spell fragments:** `/var/minis/shared/spells/<slug>.md` — create the `spells/` dir on first use; never overwrite (`-v2` suffix).
- **Agent workspace (opt-in):** `/var/minis/shared/agents/<name>/`.
- **Scratch only:** `/var/minis/workspace/<anything>` — assume it is gone next session.
- **Never, without explicit approval:** existing skill folders, `memory/`, `sync-skills.sh`, mounts, other `shared/` projects.

**Memory — default off.** The single permitted memory write without a separate approval step is the one-liner the user asked for ("remember this agent exists"): append `- <name> — <path> — <purpose> (egg YYYY-MM-DD)` under `## Agents & skills registry` in `/var/minis/memory/GLOBAL.md` (add the heading at the end of the file if it is missing). No daily-log entry, no other memory edits.

**Spell promotion:** `eggbot_scaffold.py <slug> … --spell /var/minis/shared/spells/<slug>.md` copies the fragment to `<skill>/references/spell.md`; the fragment itself is never edited or deleted.

## Freshness triggers — re-run the audit when

- the session is new or went long (hours), or
- the user mentions a new tool, MCP server, provider, mount or skill, or
- a previous creation succeeded (roster changed), or
- a path you expect is missing (`workspace/` emptiness is normal, not an error).

## MCP — the `alive:false` trap

`minis-mcp-cli list` reports a stale `alive` flag; `false` proves nothing. Before declaring a server broken, make one real call:

```sh
minis-mcp-cli tools <server> | head              # list tools = real handshake
minis-mcp-cli call <server> <tool> '<args-json>' # or one harmless call
```

The old trap (2026-12-17): the `github` server's stdio target pointed into `/var/minis/workspace/github-mcp/…`, which the app evicts. **Fixed 2026-12-18:** the GitHub MCP server v2.4.1 binary now lives at `/var/minis/shared/tools/github-mcp/github-mcp-server` (`stdio`, env `GITHUB_PERSONAL_ACCESS_TOKEN=$$CLASSIC_GITHUB_TOKEN_ABDERRAOUF_YT`) and answers with 47 tools; the config matches the context7-documented stdio shape. Workspace MCP quirks (daemon cache, token refresh) are documented in the `gmail-architect` skill.

## Sub-agents — what exists and how to add one

- Built-in: **General Sub Agent** — call `subagent_task` with `agent: "General Sub Agent"`. It runs in an isolated hidden session with its own tool loop and sees none of this conversation: the `task` brief must be self-contained.
- Registered 2026-12-18 (custom): **Verifier** `1d674834-f1b7-4fb4-a836-185ae96a20ec` · **Researcher** `b0f59a41-5cd2-4a3b-a040-61dfd16d6fb1` · **Builder** `23845fcb-3d73-4b26-a24e-4d360ca43928` · **Content Drafter** `54de5ef9-378d-4643-8712-0f8d86a410d8` · **Outreach Drafter** `33c90063-6ead-43ae-b2e5-6254f2675bdd` · **Finance Reconciler** `dffa7820-6812-4abd-b8a3-4db0f33fefa3`. `add subagents --file <json>` accepts `name`, `description` and `instructions` in one payload (tested). Edit instructions with `minis-config set subagents.<id>.instructions --file <json-string>`. `minis-config audit-revert <audit-id>` undoes a registration.
- Concurrency: max 3 sub agents run at once in a conversation; extras return `status=queued`. Roster max = 10 agents.
- Add a custom specialist (config write — the app shows the user a confirm sheet; relay the returned `user_message`):

```sh
minis-config add subagents '{"name":"Invoice Auditor","description":"Checks invoice CSV totals against line items and flags mismatches."}'
# → returns the new entry id; then set its standing instructions (≤4000 chars):
minis-config get subagents                                                   # find the id
minis-config set subagents.<id>.instructions '<text>'                        # write instruction body
minis-config set subagents.<id>.model_group ''                               # '' = auto, or a group name/id
minis-config set subagents.<id>.thinking low                                 # optional reasoning override
```

Limits: name ≤40 chars, description ≤200 chars (it is what the assistant reads to pick the specialist), instructions ≤4000 chars. `minis-config topic-help subagents` prints the exact field list.

## Clip ingest — tooling facts

- `yt-dlp` 2026.12.12 installed via pip (`/usr/bin/yt-dlp`). `ffmpeg` is NOT installed — `apk add ffmpeg/yt-dlp` fails on ICU/simdutf conflicts with the existing node/deno packages, so do not retry it; the captions path needs no ffmpeg.
- Captions path (tested 2026-12-18): `xqc-vibe-coding` (YouTube `sOTJA_XfWUA`) → 6,575-char transcript via auto captions, no video download. VTT/SRT parsing decodes HTML entities (`&amp;`, `&gt;`…) and dedupes repeated cues.
- YouTube rate-limits caption fetches fast (HTTP 429 after a handful of requests). The script now prints "rate-limited (HTTP 429) — wait a bit and retry" instead of "no captions". One clip per session usually works; wait before batching more.
- `android-speech` system recognizer is available, but **no Voice Input model is configured** (`voice_input_model.configured=false` in `android-speech status`) → `--allow-audio` fails with exit 3; it never fakes a transcript. The app's built-in **Voice Input** group is `990c53c6-41b6-4cf1-9125-24944621ad71` (`__builtin_system_speech__/system-asr-online|offline`); a duplicate group we created via minis-config was removed 2026-12-18, and adding `gemini-3.5-transcribe` / `gemini-transcribe-1` to the built-in group via minis-config returns `invalid_value`. The real picker is Settings → Model Groups → Voice Input (UI only).
- Long audio: use `eggbot_transcribe.py` (Cloudflare Whisper, tested on a 46 s webm) or the captions path; ffmpeg 9.1 is available for conversion if needed.

## Models

Provider accounts are per-box: `minis-config get providers` shows labels/types (keys are always redacted), `minis-model-use list` shows only what the `minis-model-use` tool may invoke. Skills must not name a model or provider. If a specialist needs a capability, write the capability ("can read images", "long context") and let the app's model choice handle it.

## Other helper systems worth knowing

- `shared/tools/`: `dox-init.sh`, `dox-port.sh`, `sync-skills.sh`, `prune-memory.sh`, `quarantine.sh`, `stitch-dl.py`, `mockups-gen.py`, `shot.py`, `mcp-call-file.sh` — inspect before writing anything similar.
- `/root/AGENTS.md` — global rules for coding agents (Claude Code, Codex, OpenCode, Zcode); `/var/minis/skills/` is the authoritative skill store for Minis.
- `minis-sessions-cli` — search/read past chats (`list`, `search --keywords`, `messages --id`).
- `minis-scheduled` — future reminder/follow-up prompts (fire through a system alarm; nothing runs after a turn ends unless scheduled).

## Git + DOX (added 2026-12-18)

Repos using conventional commits + GitHub-flow-style branches (local only, no remotes):

| Folder | repo branch | DOX |
|---|---|---|
| `/var/minis/skills/eggbot` | `main` (+ `feat/v1-1-close-gaps` merged) | root `AGENTS.md` + `scripts/AGENTS.md` + `tests/AGENTS.md`; `CLAUDE.md` symlink |
| `/var/minis/shared/spells` | `main` | root `AGENTS.md`; `CLAUDE.md` symlink |
| `/var/minis/shared/agents` | `main` | root `AGENTS.md` + `CLAUDE.md` symlink; charters + memory + subagent.json (paused: `_pending-*` removed) |
| `/var/minis/skills/xqc-slop-prompting` | `main` | root `AGENTS.md`; `CLAUDE.md` symlink |

- Commit subjects: `<type>(<scope>): <subject>` (feat, fix, docs, test, chore, refactor).
- Before editing a project folder, read its `AGENTS.md` chain (root → child); after a meaningful change, update the owning file and Child DOX Index.
- `sync-skills.sh` SHARED list now includes `eggbot`; `~/.claude/skills/eggbot` and `~/.zcode/skills/eggbot` are symlinks into `/root/.agents/skills/eggbot`.
