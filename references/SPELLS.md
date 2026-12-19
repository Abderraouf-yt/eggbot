# SPELLS — distilling styles and patterns into reusable instruction fragments

A **spell** is a small, reusable fragment of instruction: when to cast it, how the output should be shaped, and what must never happen. It is not a full skill — it has no tools or workflow of its own — and it can be read by a human or pasted into any prompt/skill. Full skills are built from spells (or on them).

## Inputs Eggbot accepts

- a clip: video/audio URL or file → run `scripts/eggbot_clip.py <url|file>` first (yt-dlp captions without downloading the video; output `/var/minis/workspace/eggbot-clip/<slug>.md`). No captions: supply a transcript, or `--allow-audio` (needs a configured Voice Input model — otherwise the script says so and exits 3)
- a transcript (text file, pasted lines, voice-note transcript)
- 1–N examples of the desired output (emails, posts, prompts, code comments, UI copy)
- a URL or document describing a method/style (read it — `browser_use fetch`, `curl`, file_read)
- an image (use `read_image` with a focused prompt)
- a description of the style in the user's own words

If the sample is thin (one line), ask for one more example before distilling — one sample gives a caricature, two give a pattern. Never invent the source material.

## Extraction rubric — five passes, one at a time

1. **Structure** — what parts appear, in what order, how long each is, what's omitted. Write the skeleton as an ordered list.
2. **Tone / voice** — diction, rhythm, sentence length, person, formality, emoji/punctuation habits, words it loves, words it never uses. Quote 3–5 tell-tale phrases from the sample as evidence.
3. **Prompting style** — how the sample instructs (if it's a prompt/method): rules vs examples, imperative vs narrative, delimiters/formatting, how constraints are phrased, how the model is addressed.
4. **Constraints** — what the sample refuses to do, hard limits, safety rails, non-negotiables. Phrase each as "never …" or "always …".
5. **Signature moves** — 2–3 distinctive habits that make the sample recognisable (a recurring opener, a rhetorical move, a formatting quirk, a diagnosis-before-advice pattern). If a move is absent, don't invent one.

Then compress: the spell should be short enough to paste anywhere — target 30–80 lines.

## Spell anatomy (see `templates/SPELL.md.tpl`)

```markdown
# Spell: <slug>

**Cast when:** <one line trigger>
**Pairs with:** <skill or context, optional>

## Shape
1. …
2. …

## Voice
- …

## Rules
- Always …
- Never …

## Exemplars
Before: "…"
After:  "…"

## Source evidence
- From: <file/URL/transcript ref> — <the 3 quoted tells>
```

## Validate the spell

- **Replay test:** take 2–3 neutral lines (or a fresh input) and apply only the spell's rules by hand. Compare to the sample's register. Show the user one "spell output vs sample" pair.
- **Falsifiability:** every rule should be checkable. "Warm tone" is not a rule; "short sentences; never exclamation marks; names the reader once" is.
- If the replay sounds off, the missing rule usually comes from pass 2 (voice) or pass 5 (signature moves) — go back to the sample, don't guess.

## Where spells live

- `/var/minis/shared/spells/<slug>.md` — durable fragment library.
- Never overwrite: if the slug exists, write `<slug>-v2.md` and tell the user.
- **Promote to skill** only when the user wants it auto-loaded (or after a second reuse). See "Promotion path" below. A spell that is really a multi-step job belongs in Forge from the start.

## Learning loop — ledger and usage

The library is tracked by `scripts/eggbot_spells.py` (default root `/var/minis/shared/spells`):

| Command | What it does |
|---|---|
| `add <slug> --cast-when "…" [--file NAME]` | register an existing `<slug>.md` in `index.json`, regenerate `INDEX.md` |
| `use <slug> [--note "…"]` | count one cast: bump `uses` / `last_used`, append a line to `USAGE.md` |
| `promote <slug> --skill <name>` | mark the spell promoted to `/var/minis/skills/<name>` (must exist) |
| `list` / `stats` | status table · promotion candidates (uses ≥2, not promoted) |

Rules:
- Register right after writing the spell; never edit `INDEX.md` by hand (the script owns it).
- Count a cast every time the spell is actually applied (`use <slug> --note "<where/what>"`).
- At `uses ≥ 2` and not promoted, `stats` flags a candidate → offer promotion in the next hand-off or nightly pass.
- Refining from new samples = write `<slug>-v2.md` + `add <slug>-v2 …`; never rewrite the original.
- The folder keeps its own `AGENTS.md` (DOX) and git repo (conventional commits).

## Promotion path (spell → skill)

Offer promotion at delivery and again each time the spell is reused; promote only on the user's yes.

1. User says `eggbot promote <slug>` (or `eggbot forge <slug> --from-spell …`). Run:

```sh
python3 /var/minis/skills/eggbot/scripts/eggbot_scaffold.py <slug> \
  --title "<Title>" --desc "<what it does + Use when …>" \
  --spell /var/minis/shared/spells/<slug>.md
```

The scaffold creates a brand-new `/var/minis/skills/<slug>/` and copies the fragment to `references/spell.md` (refuses if the skill folder already exists — pick a new slug or ask the user).

2. Write the SKILL.md **around** the spell: the spell is the voice/shape layer; the skill adds the trigger, workflow, tools and verification. Add a line `Promoted from: /var/minis/shared/spells/<slug>.md` to the skill.
3. Validate (`eggbot_validate.py <slug>` → PASS), mark the promotion (`eggbot_spells.py promote <slug> --skill <slug>`), commit the skill, and hand over.
4. The original fragment stays untouched — do not edit or delete it, even to add a "promoted" note (if the user wants that note, it's an approved minimal edit).
5. If the user only wants to *cast* the spell occasionally, skip promotion — point prompts at the fragment path instead.
- Mention the spell in your handoff: path, cast-when line, and one example of casting it.

## Worked mini-example

Sample: three terse French WhatsApp replies from a clinic reception that say "Bonjour + answer + next step + no punctuation at the end".
Extraction: Structure = greeting, one-sentence answer, one next step. Voice = vouvoiement, no emoji, short sentences. Constraints = never gives medical advice, never gives a price. Signature = always ends with a question or a single concrete next step.
Spell saved as `/var/minis/shared/spells/clinic-reception-whatsapp.md`; replay on a new question produces a matching reply; the clinic-front-door skill can pair with it.
