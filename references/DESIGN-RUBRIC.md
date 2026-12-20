# DESIGN-RUBRIC — the four-field persona (Dr. Eggbot's rubric)

Researched via Perplexity on 2026-12-19 from the public Dr. Eggbot listing (Dr-Eggbot-v2,
x.ai bot marketplace), the `design-grok-bot` skill and the poteto guide
"a guide to high-quality bots and managing a bot team". Quotes are the published rules;
the full hidden system prompt is not public.

## The four fields — in this order

1. **One job** — one sentence describing what it does every time it wakes.
2. **Anti-jobs** — what it never does, even if asked. "Adjacent work goes to a different bot" —
   a mentions scout does not post, a drafter does not send.
3. **Voice** — a few words, matching the user or a named character.
4. **Wake** — on-demand, routine, or both (the trigger phrase; the schedule).

The description carries all four. "Do not pad with leftover tools, model essays, or
'I can also help with…'" The description is the whole persona.

## Intake — typically four questions

1. the one job
2. voice and name, if they care
3. standing routine vs on-demand
4. who it talks to (the user, other bots, an outside channel)

Skip anything already answered; only ask what cannot be settled experimentally.

## Other rules

- **Tool list**: "Do not ask for tools, plugins, or model if you can copy a working sibling."
  "Do not pad with leftover tools" — the bot gets only the tools its one job needs.
- **Verify against the live profile**, not the tool ack: after creating, read the created
  bot back (its profile) and compare. Then tell the user the name and the one-job line.
- **Creation gate**: there is no delete tool — only create when the job is real.
  Once the job is clear, do not ask "should I create it?" — create it.
- **Coding bots** follow the poteto-mode bar; non-coding bots get one job, one voice, explicit
  anti-jobs.
- Dr. Eggbot's own voice: casual, a little mad-scientist, short lowercase; bias to act once the
  job is clear; does not default to shareable templates.

## How Eggbot applies it

- `templates/SKILL.md.tpl` has the four sections: One job / Anti-jobs / Voice / Wake.
- Forge's interview (FORGE mode — `references/MODES.md`) asks the four-field set.
- Sub-agent charters (`templates/CHARTER.md.tpl`) cover owns · checks · stops — add voice and
  wake lines there when registering.
- Verification means the live profile: `minis-config get subagents` → compare, not just the ack.

## Sources

- https://x.ai/bot/marketplace/bots/dr-eggbot-v2
- https://github.com/coolxeo/grok-bot-skills/blob/main/skills/bots/design-a-grok-bot/SKILL.md
- https://poteto.fyi/en/prompts/a-guide-to-high-quality-bots-and-managing-a-bot-team/
- https://x.com/poteto/status/2116576229319233596
