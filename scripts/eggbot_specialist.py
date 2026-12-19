#!/usr/bin/env python3
"""Eggbot specialist — forge a specialist in one deterministic step.

Creates, under <root>/<slug>/ (default /var/minis/shared/agents):
  charter.md      — role contract (owns · checks · stops · memory · routines · trust ladder)
  memory.md       — lasting rules + dated work log
  subagent.json   — minis-config registration payload (name, description, instructions ≤4000)

With --register it runs `minis-config add subagents --file subagent.json` (the app asks the
user to confirm). Without it, you get the exact next command to run.

Never overwrites: exits 2 if the folder or the roster name already exists.

Usage:
  eggbot_specialist.py <slug> --name "Content Drafter" --desc "Drafts; never publishes." \
      --mission "Turns briefs into drafts — always drafts, never publishes." \
      [--owns "outlines; body copy; rewrites"] [--good "every claim cites its source"] \
      [--stops "send; spend; publish; delete"] [--tools "shell_execute, file_read"] \
      [--no-touch "inboxes, CRM, skill folders, memory"] [--root DIR] [--register]
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

DEFAULT_ROOT = "/var/minis/shared/agents"
SLUG_RE = re.compile(r"^[a-z][a-z0-9-]{1,47}$")


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


def split_list(s, fallback):
    items = [x.strip() for x in (s or "").split(";") if x.strip()]
    return items or fallback


def roster_names():
    try:
        r = subprocess.run(["minis-config", "get", "subagents"], capture_output=True, text=True, timeout=20)
        v = json.loads(r.stdout).get("value", "")
        inner = json.loads(v) if isinstance(v, str) else v
        return [a.get("name", "") for a in inner.get("agents", [])]
    except Exception:
        return []


def build_instructions(slug, name, mission, owns, good, stops, tools, no_touch):
    owns_s = "; ".join(owns)
    good_s = "; ".join(good)
    stops_s = "; ".join(stops)
    return (
        f"Role: {mission}\n\n"
        f"Non-destructive: write ONLY where the brief allows; never modify, delete or rename anything else. "
        f"No installs, no git pushes, no secrets; reference env vars by name only. Never touch: {no_touch}.\n\n"
        f"Owns: {owns_s}.\n"
        f"What good looks like (checks): {good_s}. Unverified items are labelled UNVERIFIED; guesses are listed separately.\n"
        f"Where it stops: never {stops_s}. Anything that sends, spends, publishes or deletes — or cannot be undone in a minute — is parked for the user as a labelled draft.\n"
        f"Process: 1. Read the brief and the sources. 2. Do the job inside the brief's boundaries. 3. Self-check against the checks above. "
        f"4. Return: verdict first, evidence (command output / paths), guesses, skipped items.\n"
        f"Charter + memory: read /var/minis/shared/agents/{slug}/charter.md at the start of every run. "
        f"Append a dated lesson to /var/minis/shared/agents/{slug}/memory.md only when the brief allows writes to that file.\n"
        f"Report: verdict first; what needs the user; what you would verify next."
    )


def build_charter(slug, name, mission, owns, good, stops, tools, no_touch):
    bullet = lambda xs: "\n".join(f"- {x}" for x in xs)
    return f"""# Charter: {name}

**Role:** {mission}
**Created:** {date.today().isoformat()} · **Status:** active
**Workspace:** `/var/minis/shared/agents/{slug}/`

## 1. Owns

{bullet(owns)}

## 2. What good looks like (checks, not adjectives)

{bullet(good)}
- Every claim cites a source: a path, command output, or URL + date.
- Anything unverified is labelled UNVERIFIED; guesses are listed separately.

## 3. Where it stops

**Always OK alone** (reversible in under a minute): read, list, diff, draft files in its own workspace, run read-only checks.

**Always park for the user** (send · spend · publish · delete): {"; ".join(stops)}.

Gate rule: if it cannot be undone in a minute, it waits — ask via `user_ask`, or return the action as a labelled draft.

## 4. Tools & plugins

- Uses: {tools}.
- Never touches: {no_touch}.

## 5. Memory

- Shared facts (all agents): `/var/minis/memory/GLOBAL.md` — read-only.
- Own memory: `./memory.md` — lasting rules + dated work log.

## 6. Routines

| Trigger | What runs | Notes |
|---|---|---|
| manual — `subagent_task(agent="{name}")` | the charter's job | default |

## 7. Trust ladder

Current stage: **week 1 (draft-only)** — advance only when the user says so.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--name", required=True)
    ap.add_argument("--desc", required=True)
    ap.add_argument("--mission", required=True)
    ap.add_argument("--owns", default="")
    ap.add_argument("--good", default="")
    ap.add_argument("--stops", default="send; spend; publish; delete")
    ap.add_argument("--tools", default="shell_execute, file_read")
    ap.add_argument("--no-touch", default="inboxes, CRM, skill folders, memory")
    ap.add_argument("--root", default=DEFAULT_ROOT)
    ap.add_argument("--register", action="store_true")
    a = ap.parse_args()

    slug = a.slug.strip()
    name = a.name.strip()
    desc = a.desc.strip()
    if not SLUG_RE.match(slug):
        die(f"invalid slug '{slug}' (lowercase kebab, 2-48 chars)")
    if len(name) > 40:
        die(f"name is {len(name)} chars (max 40)")
    if len(desc) > 200:
        die(f"description is {len(desc)} chars (max 200)")
    if not a.mission.strip():
        die("--mission is required")

    root = Path(a.root)
    target = root / slug
    if target.exists():
        die(f"REFUSED: {target} already exists — eggbot never overwrites.", 2)

    names = roster_names()
    if any(n.lower() == name.lower() for n in names):
        die(f"REFUSED: a sub-agent named '{name}' is already registered in the roster.", 2)

    owns = split_list(a.owns, [a.mission.strip()])
    good = split_list(a.good, ["Every claim cites a source (path, command output, URL + date)"])
    stops = split_list(a.stops, ["send", "spend", "publish", "delete"])

    instructions = build_instructions(slug, name, a.mission.strip(), owns, good, stops, a.tools, a.no_touch)
    if len(instructions) > 4000:
        die(f"instructions would be {len(instructions)} chars (max 4000) — shorten --owns/--good/--stops.")

    target.mkdir(parents=True)
    files = []
    (target / "charter.md").write_text(build_charter(slug, name, a.mission.strip(), owns, good, stops, a.tools, a.no_touch))
    files.append(str(target / "charter.md"))
    (target / "memory.md").write_text(
        f"# Memory — {name}\n\nLasting rules from corrections (append-only, dated):\n- (none yet)\n\n"
        f"## Work log\n- {date.today().isoformat()} — charter created (egg {date.today().isoformat()})\n")
    files.append(str(target / "memory.md"))
    payload = {"name": name, "description": desc, "instructions": instructions}
    (target / "subagent.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    files.append(str(target / "subagent.json"))

    print("created:")
    for f in files:
        print("  " + f)
    print(f"instructions: {len(instructions)} chars · desc: {len(desc)} · name: {len(name)}")

    if a.register:
        r = subprocess.run(["minis-config", "add", "subagents", "--file", str(target / "subagent.json"),
                            "--caption", f"Eggbot: register the {name} specialist"],
                           capture_output=True, text=True, timeout=200)
        print(r.stdout[-800:] if r.stdout else r.stderr[:400])
        ok = '"ok": true' in r.stdout or '"ok":true' in r.stdout
        if not ok:
            print("registration not confirmed — re-run: minis-config add subagents --file "
                  f"{target / 'subagent.json'} --caption \"Eggbot: register the {name} specialist\"")
            sys.exit(3)
    else:
        print(f"next: minis-config add subagents --file {target / 'subagent.json'} "
              f"--caption \"Eggbot: register the {name} specialist\"")


if __name__ == "__main__":
    main()
