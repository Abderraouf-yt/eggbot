# Eggbot modes — forge · distill · audit

The three modes behind the wedge. `SKILL.md` carries the wedge — **conduct**; this file carries the rest.

## FORGE — create an agent or skill

Fast path (one command): `python3 /var/minis/skills/eggbot/scripts/eggbot_forge.py <name> --title "<Title>" --desc "<one-line>" [--keyword K] [--workspace]` — audit + collision check + interview reminders + scaffold + validate + handover checklist. Then write the files and run the smoke suite.

1. **Audit + collision check first.** `python3 /var/minis/skills/eggbot/scripts/eggbot_audit.py <keyword>`. Read overlapping SKILL.md files. State: "existing X covers…, new skill is justified because…" — or pivot to extend.
2. **Interview — the four fields, max 4 questions on a card** (`user_ask`). Ask only what changes the build; skip anything the environment or the message already answers:
   - **One job** — one sentence + the trigger phrase that should load it; inputs in, outputs out.
   - **Anti-jobs** — what it never does, even if asked ("never emails, never touches money"); the adjacent verb goes to a different skill.
   - **Voice + wake** — a few words for its register; on demand (trigger) or a routine? who does it talk to — you, other agents, an outside channel?
   - **Reach + proof** — tools/files/data it may touch (and what it must not); the check that proves it worked; skill only, registered sub-agent, or own workspace?
3. **Design in the head, then on paper.** The artifact states its four fields in order — **One job · Anti-jobs · Voice · Wake** (sections in `templates/SKILL.md.tpl`; rubric: `references/DESIGN-RUBRIC.md`). Name: lowercase kebab, ≤28 chars. Description: ONE line, ≤1024 chars, action + "Use when…" triggers. `SKILL.md` ≤500 lines; depth goes to `references/`; fragile steps go to `scripts/`; boilerplate to `templates/`.
4. **Scaffold.** `python3 …/scripts/eggbot_scaffold.py <name> --title "<Title>" --desc "<one-line>"` — refuses to overwrite; creates `SKILL.md` + `agents/openai.yaml` (Codex interface metadata from title/desc: `--no-interface` skips it, `--manual-only` sets `allow_implicit_invocation: false`, `--short-desc` / `--default-prompt` override). Add `--workspace` to also create `/var/minis/shared/agents/<name>/README.md`.
5. **Write the skill.** Follow `templates/SKILL.md.tpl` conventions; add references/scripts/templates as needed. Every script is run once against a fixture before shipping.
6. **Validate.** `python3 …/scripts/eggbot_validate.py <name>` — must PASS (frontmatter, line count, refs exist, no placeholder markers).
7. **Optional registrations (only if asked):**
   - **Workspace** — `scaffold --workspace` already created `shared/agents/<name>/README.md`.
   - **Register as named sub-agent** — first write its charter `shared/agents/<slug>/charter.md` from `templates/CHARTER.md.tpl` (owns · checks · stops · trust ladder) and derive the instructions from it. Full command template in `templates/SUBAGENT-REGISTER.md`: `minis-config add subagents '{"name":"…","description":"…"}'` → id from `applied[0].new` → `minis-config set subagents.<id>.instructions --file <json-string-file>` (≤4000 chars) → optional `model_group` / `thinking` → `minis-config get subagents` to verify → relay the app's `user_message`. Limits: name ≤40, description ≤200, instructions ≤4000, roster max 10. Exit 124/125/126 = nothing changed; report, don't retry silently. **Verify against the live profile**: read `minis-config get subagents` back and compare what is stored with the charter — never trust the write acknowledgement alone.
8. **Hand over:** path, how to invoke, one example prompt, validation evidence. Offer to register a sub-agent/workspace if not yet done; offer the one-line GLOBAL.md registry note only if the user says "remember this agent exists".

Full script + interview bank + delivery format: `references/CREATION-PLAYBOOK.md`. Sibling skills to consult, not duplicate: `skill-creator`, `book-to-skill`, `self-improving-agent`.

## DISTILL — turn style / patterns into a spell

A **spell** is a compact, reusable instruction fragment: when to cast it, voice/structure rules, constraints, one or two exemplars. Fragments live in `/var/minis/shared/spells/<slug>.md`. The library has a ledger (`scripts/eggbot_spells.py`): `add` registers a spell, `use` counts a cast (appended to `USAGE.md`), `stats` flags promotion candidates (uses ≥2). Promote to a full skill only if the user wants it auto-loaded.

1. Take the sample (clip, transcript, examples, or a description). For a **video/audio URL or file**, run `python3 /var/minis/skills/eggbot/scripts/eggbot_clip.py <url|file>` first — yt-dlp pulls captions without downloading the video; no captions → it reports how to supply a transcript or use `--allow-audio` (needs a configured Voice Input model). Other inputs: read the file/URL; if it's an image, `read_image`; don't guess.
2. Extract, one pass per dimension: **structure** (order of parts, section skeleton, length), **tone/voice** (diction, rhythm, sentence length, do/don't words), **prompting style** (how it instructs: rules vs examples, imperative vs narrative, formatting), **constraints** (what it never does), **signature moves** (2–3 distinctive habits).
3. Write the spell with `templates/SPELL.md.tpl`: name, trigger, the five dimensions, before/after examples, composition notes (pair with which skill?).
4. Validate against the sample: replay 2–3 lines through the spell's rules — do they come out sounding like the sample? Show the user one test output.
5. Save to `/var/minis/shared/spells/<slug>.md` (never overwrite; suffix `-v2` if it exists), then register it: `python3 /var/minis/skills/eggbot/scripts/eggbot_spells.py add <slug> --cast-when "<one line>"`. Record each cast with `… use <slug> --note "<why>"`; `… stats` flags promotion candidates at uses ≥2. Offer promotion via Forge (`--spell`), then mark it `… promote <slug> --skill <name>`.

Method + extraction rubric: `references/SPELLS.md`.

## AUDIT — read-only environment report

`python3 /var/minis/skills/eggbot/scripts/eggbot_audit.py [keyword] [--json]` — skills, workspace, shared, mounts, memory, MCP, subagents, charters, spells, mirrors.
