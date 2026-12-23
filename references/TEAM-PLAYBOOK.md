# TEAM-PLAYBOOK — the Grok Bot model, mapped to Eggbot

Reverse-engineered 2026-12-18 from the X post (@0xkryzer, 2026-12-16), the Grok Bot docs
(docs.grok.com/grok-bot: how-grok-bot-works, bots, computer-and-apps, routine-triggers), and the
playbook "From Zero to a Running Company: The Grok Bot Agent Team Playbook".

## What Grok Bot actually does (compressed)

- A **Bot is a durable teammate**: a name, one job, its own conversation, its own memory that
  develops over time. You talk mostly to a **primary Bot** that coordinates the others. The docs'
  best-practices line: "To set up several Bots at once, start from **dr eggbot**" — the bot that
  builds bots.
- **One shared cloud computer per account**: browser, CLI, files; sessions persist between tasks;
  each Bot gets its own screen but they are not security boundaries.
- **Plugins**: account-level app connections (Gmail, Drive, Calendar, Slack, Notion, GitHub,
  Salesforce, HubSpot…) + custom MCP servers + the browser for sites with no app. Credentials never
  go through chat — Vault / 1Password / Secure Form / secure secret card.
- **Memory — three layers**: shared facts about you (all Bots) · the Bot's own rules + dated work
  log · (team) shared project memory. Memory is not a source of truth for changing numbers.
- **The charter is the hire**: what it owns · what good looks like (checks, not adjectives) ·
  where it stops (always-alone, reversible-in-a-minute vs must-park: send · spend · publish · delete).
- **Approval (Auto Review)**: every action checked; "Ask first" rules on send/publish/delete; only
  the user's own messages count as instructions (prompt-injection guard).
- **Routines / triggers**: schedule (≥5 min), Slack, GitHub, Teams, Linear, Sentry, PagerDuty,
  Gmail, bot email, webhook, watch-app/page.
- **Skills**: "get a task working once, save it as a skill, then create a routine that runs it".
- **Receipts ("show the tape")**: finished work + sources + guesses listed separately + skipped &
  why. "If it can't show how it got a number, it leaves the number out."
- **Trust ladder**: week 1 draft-only → week 2 approve each action → week 3 routine + escalate
  exceptions → week 4 scheduled runs + weekly summary.
- **Roster**: a coordinator + 4–6 specialists with tight charters (Research, Content, Sales,
  Engineering, Finance), plus a reviewer that rejects below-standard work.

## Parity map — Grok Bot → Eggbot / Minis

| Grok Bot | Eggbot / Minis equivalent | Parity |
|---|---|---|
| Bot = durable role | subagent config + `charter.md` + `memory.md` + workspace under `shared/agents/<name>/` | partial — no cloud VM, runs only when delegated |
| Primary Bot / Dr. Eggbot | Eggbot skill, Conduct mode (Chief-of-Staff) | adapted |
| Plugins (apps) | MCP servers: `google-workspace` (Gmail/Drive/Calendar), `github`, `cloudflare`, `cloudflare-docs`, `stitch`, `context7`, `got-mcp`; `exa-search` via skill script | partial — smaller catalogue; **github MCP repaired 2026-12-18** (v2.4.1, durable path) |
| Custom MCP connector | `minis-mcp-cli add --name … --url/--command` | yes |
| Cloud computer | the `/var/minis` sandbox (Alpine PRoot), shared by all agents; `workspace/` is evicted | adapted — no per-bot screen; durable paths only |
| Shared "About you" memory | `/var/minis/memory/GLOBAL.md` (+ `SOUL.md`) — agents read, never write | read-only for agents |
| Per-bot rules + dated work log | `shared/agents/<name>/charter.md` + `memory.md` (+ optional `README.md`) | yes — convention added 2026-12-18 |
| Charter (owns / checks / stops) | `templates/CHARTER.md.tpl` → `charter.md` | yes |
| Approval rules (Ask first) | behavioural gate: charters + brief constraints + `user_ask` before send/spend/publish/delete — no enforced interception in Minis | partial — enforce through briefs + Conduct's verification gate |
| Scheduled routines | `minis-scheduled` (time / interval / on-completion, fires through a system alarm) | yes |
| Event triggers (Slack, GitHub, Gmail, webhook, watch) | **bridged**: Cloudflare Worker `egg-inbox` (POST /hook stores events in KV, hourly heartbeat) + `eggbot_inbox.py` poll + `minis-scheduled`; GitHub webhooks work through the Worker | partial — external services must POST to the Worker; polling, not instant |
| Skills from a recorded task | Eggbot Forge (scaffold + validate) + `skill-creator` | yes |
| Receipts / "show the tape" | `templates/RECEIPTS.md.tpl` + ORCHESTRATION verification gate | yes — convention added 2026-12-18 |
| Department roster | 6 specialists with charters: Researcher, Builder, Verifier, Content Drafter, Outreach Drafter, Finance Reconciler (+ General Sub Agent) | yes — roster 7/10 |
| Team handoffs / group chat | `subagent_task` fan-out + ledger; no bot-to-bot spawning or shared group thread | partial |
| Shareable Bot templates | copy the skill folder + charter + memory skeleton | partial — no gallery |

## What we deliberately do NOT duplicate

- Always-on cloud VM per bot, live browser screens, screen watching (Minis has no such runtime;
  subagents run inside the app sandbox and only while delegated).
- Enforced Auto Review interception (Minis has no action broker; only `minis-config` writes show
  a confirm sheet). We replace it with charter boundaries + `user_ask` on irreversible steps.
- Event triggers — bridged via the Cloudflare `egg-inbox` Worker (see `BRIDGES.md`); still no native in-app trigger surface.
- Vault / saved cards / password autofill.

## How to use this file

- Dr. Eggbot's own design rubric (four fields, intake, live-profile verification): `references/DESIGN-RUBRIC.md`.
- When the user asks for "the Grok Bot setup": apply rows marked **yes** literally (charter →
  `charter.md`, memory → `memory.md`, receipts → `RECEIPTS.md.tpl`, roster → registered
  specialists), state the rows marked **partial/missing** instead of pretending they exist.
- When creating a new specialist: copy `templates/CHARTER.md.tpl` into its workspace first, then
  derive the subagent `instructions` from the charter (≤4000 chars).
- When reporting any finished job: write/attach a receipts block (`templates/RECEIPTS.md.tpl`).

## Sources

- https://docs.grok.com/grok-bot/how-grok-bot-works
- https://docs.grok.com/grok-bot/bots
- https://docs.grok.com/grok-bot/computer-and-apps
- https://docs.grok.com/grok-bot/routine-triggers
- "From Zero to a Running Company: The Grok Bot Agent Team Playbook" — @N01ennn (X long-form, 2026) — link dropped 2026-12-23: its mirror domain is flagged by security scanners
- X post by @0xkryzer (2026-12-16) — link dropped for the same reason
