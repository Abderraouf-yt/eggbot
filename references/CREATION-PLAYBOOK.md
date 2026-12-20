# CREATION-PLAYBOOK — Forge mode, step by step

The full operating procedure behind the FORGE mode (`references/MODES.md`). Follow it in order; don't skip the audit or the collision check.

## 0. Audit + collision check

```sh
python3 /var/minis/skills/eggbot/scripts/eggbot_audit.py <keyword>
```

Read the SKILL.md of every plausible match. Report to the user in one or two lines: what exists that is close, and why the new skill is different — or pivot to "extend X instead". Never scaffold before this.

## 1. Interview (max 4 questions per card, `user_ask`)

Only ask what changes the build. Skip anything answerable from the environment or the user's own message.

Question bank — the four fields (pick the minimum set; skip what is already answered):

1. **One job** — "In one sentence, what should this agent do — and what will you type when you want it? What does it receive and leave behind?"
2. **Anti-jobs** — "What must it never do, even if asked? What may it touch (folders, tools, accounts, MCP)?"
3. **Voice + wake** — "A few words for its register? On demand, a routine, or both — and who does it talk to (you, other agents, an outside channel)?"
4. **Proof + form** — "How will we know it worked — one check we can run or inspect? Skill only, a registered sub-agent, its own workspace at `shared/agents/<name>/`, or several?"

If the user is unavailable (card timeout) and the task is low-risk, proceed on stated assumptions and label them. Never assume a permission to touch existing files.

## 2. Design

### The four fields (Dr. Eggbot's rubric — full text: `references/DESIGN-RUBRIC.md`)

Every artifact states, in order:

1. **One job** — one sentence: what it does every time it loads.
2. **Anti-jobs** — what it never does, even if asked; adjacent work goes to a different skill ("a mentions scout does not post, a drafter does not send").
3. **Voice** — a few words, matching the user.
4. **Wake** — on-demand (trigger phrases) or a routine (schedule).

The description carries all four. No padding: no leftover tools, no model essays, no "I can also help with…".

- **Name**: lowercase kebab, ≤28 chars, says the job (`invoice-chaser`), no `helper`/`tool` filler, no `eggbot-` prefix (that prefix is reserved for Eggbot's own files).
- **Description**: one line, ≤1024 chars, structure = *what it does* + *"Use when …"* with real user phrases (English + the user's working language if different). This line is the only thing the app shows when deciding to load the skill — write it for the trigger, not for looks.
- **Shape**: list the files you intend to write — SKILL.md, plus references/scripts/templates only where they earn their place. Prefer one clear SKILL.md over many thin files.
- **Freedom level**: fragile/exact steps → script; preferred pattern → pseudocode in the body; open-ended → text instructions only.
- **Model check**: would this work on any model the box might run? Replace any model-specific trick with a capability statement.

## 3. Scaffold (never overwrite)

```sh
python3 /var/minis/skills/eggbot/scripts/eggbot_scaffold.py <name> \
  --title "<Human Title>" --desc "<one-line description>" [--workspace]
```

Refuses with exit 2 if the skill folder (or workspace, with `--workspace`) already exists — that is the safety catch; do not work around it with `mkdir`. Choose a new name, or ask the user to approve editing the existing one. When promoting a spell (see `references/SPELLS.md`), add `--spell /var/minis/shared/spells/<slug>.md` — it is copied to `references/spell.md`; the original fragment is never modified.

## 4. Write

- Fill SKILL.md from the scaffold. Sections that work well: what it is → when to use → workflow numbered → rules/limits → how to verify → references.
- The scaffold has already written `agents/openai.yaml` (Codex interface metadata: `display_name` ≤64, `short_description` / `default_prompt` ≤1024). Keep it in sync with the description; `--no-interface` skips it, `--manual-only` sets `allow_implicit_invocation: false` for explicit-only skills, `--short-desc` / `--default-prompt` override the derived text. Schema: `references/SKILL-CONTRACT.md`.
- Add references only for depth an agent reads selectively; list each one in SKILL.md so it is discoverable.
- Scripts: write, `chmod +x`, run once against a real fixture and paste the result into your verification notes.
- No secrets; env vars by name only. No persona voice in the artifact.
- Keep the artifact in the user's working language; code/comments in English is fine.

## 5. Validate

```sh
python3 /var/minis/skills/eggbot/scripts/eggbot_validate.py <name>
```

Must print PASS (exit 0). Warnings about missing referenced files must be fixed or the reference removed. Then smoke-test the skill's first real move (e.g. run its main script on a sample) — validation is structural, not behavioural.

## 6. Optional registrations (user asked for them only)

- **Workspace**: `/var/minis/shared/agents/<name>/README.md` from `templates/AGENT-WORKSPACE.md.tpl` (scaffold `--workspace` did this), plus a `state.md` if the agent keeps state.
- **Register as named sub-agent** — exact command sequence, limits and instructions skeleton: `templates/SUBAGENT-REGISTER.md`. Summary:

```sh
minis-config add subagents '{"name":"<Name ≤40>","description":"<what + when ≤200>"}'          # id in applied[0].new
python3 -c 'import json,sys; open("/tmp/eggbot-instr.json","w").write(json.dumps(open(sys.argv[1]).read()))' instructions.txt
minis-config set subagents.<id>.instructions --file /tmp/eggbot-instr.json                     # ≤4000 chars
minis-config set subagents.<id>.thinking low                                                   # optional
minis-config get subagents                                                                    # verify
```

Every `minis-config` write pops the app confirmation sheet; relay the returned `user_message`. Exit 124/125/126 = timed out / rejected / denied → nothing changed; report it, do not retry silently. After approval the name becomes selectable as `agent:` in `subagent_task`. Roster max 10 (1 built-in + 9 custom); the built-in's instructions are NOT prepended to custom agents.

## 7. Hand over

Deliver in chat, concise:

- **Created:** exact paths (list every file).
- **Invocation:** the trigger phrase + one concrete example prompt.
- **Validation:** the PASS line and any smoke-test output.
- **Not done / unverified:** anything you did not test.

## Failure rules

- Target exists → stop, report the collision, offer new name or extension request. Never delete/rename the existing folder.
- Validation fails on something structural (frontmatter) → fix and re-run; don't argue with the validator.
- User's request collides with a hard constraint (e.g. "also update my old skill") → do the new part, then ask explicitly for the edit with the exact diff shown.
- Anything unclear about permissions → `user_ask` confirm card before the write.
