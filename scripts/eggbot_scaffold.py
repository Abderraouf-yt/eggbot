#!/usr/bin/env python3
"""Eggbot scaffold — create a NEW skill folder from the template.

Never overwrites: exits 2 if the target skill dir (or workspace) already exists.
Only creates files inside the new skill dir (and, with --workspace, the new
agent workspace dir). Touches nothing else.

Usage:
  eggbot_scaffold.py <name> --title "<Title>" --desc "<one-line description>" [--workspace]
                      [--spell FILE] [--no-interface] [--manual-only]
                      [--short-desc TEXT] [--default-prompt TEXT]
                      [--skill-root DIR] [--agents-root DIR]
"""
import argparse
import re
import shutil
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
TPL = HERE.parent / "templates"
NAME_RE = re.compile(r"^[a-z][a-z0-9-]{1,27}$")


def die(msg, code=1, extra=None):
    print(msg, file=sys.stderr)
    if extra:
        print(extra, file=sys.stderr)
    sys.exit(code)


def yq(s):
    """YAML double-quoted scalar, single line."""
    s = " ".join(s.split())
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def interface_text(name, title, desc, manual_only, short_desc="", default_prompt=""):
    """Render agents/openai.yaml (Codex skill interface metadata) from title/desc."""
    first = re.split(r"(?<=[.!?])\s+", desc.strip())[0] if desc.strip() else title
    short = short_desc.strip() or first
    dp = default_prompt.strip()
    if not dp:
        tail = first.rstrip(" .")
        tail = (tail[:1].lower() + tail[1:]) if tail else title.lower()
        dp = f"Use ${name} to {tail}."
    tpl = (TPL / "openai.yaml.tpl").read_text()
    policy = "policy:\n  allow_implicit_invocation: false" if manual_only else ""
    out = (tpl.replace("{{display_name}}", yq(title[:64]))
              .replace("{{short_description}}", yq(short[:1024]))
              .replace("{{default_prompt}}", yq(dp[:1024]))
              .replace("{{policy_block}}", policy))
    return "\n".join(line for line in out.splitlines() if line.strip()) + "\n"


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("name")
    ap.add_argument("--title", default="")
    ap.add_argument("--desc", default="")
    ap.add_argument("--workspace", action="store_true", help="also create /var/minis/shared/agents/<name>/README.md")
    ap.add_argument("--spell", default="", help="spell fragment to copy into <skill>/references/spell.md (promotion)")
    ap.add_argument("--no-interface", action="store_true", help="skip agents/openai.yaml (Codex interface metadata)")
    ap.add_argument("--manual-only", action="store_true", help="in agents/openai.yaml: policy.allow_implicit_invocation false")
    ap.add_argument("--short-desc", default="", help="override interface.short_description")
    ap.add_argument("--default-prompt", default="", help="override interface.default_prompt")
    ap.add_argument("--skill-root", default="/var/minis/skills")
    ap.add_argument("--agents-root", default="/var/minis/shared/agents")
    a = ap.parse_args()

    name = a.name.strip()
    if not NAME_RE.match(name):
        die(f"invalid name '{name}': lowercase kebab (a-z, 0-9, -), 2-28 chars, starts with a letter.")
    if name == "eggbot":
        die("'eggbot' is reserved — it is the meta-agent itself.")

    skill_root = Path(a.skill_root)
    skill_dir = skill_root / name
    ws_dir = Path(a.agents_root) / name

    if skill_dir.exists():
        die(f"REFUSED: {skill_dir} already exists. eggbot never overwrites — pick a new name, "
            f"or ask the user to approve editing the existing skill.", 2)
    if a.workspace and ws_dir.exists():
        die(f"REFUSED: workspace {ws_dir} already exists. Nothing was created.", 2)

    spell_path = Path(a.spell) if a.spell else None
    if spell_path and not spell_path.is_file():
        die(f"REFUSED: spell file not found: {spell_path}. Nothing was created.", 1)

    title = a.title.strip() or name.replace("-", " ").title()
    desc = a.desc.strip() or "TODO one-line description — what it does and when to use it."
    today = date.today().isoformat()

    tpl = (TPL / "SKILL.md.tpl").read_text()
    body = (tpl.replace("{{name}}", name)
               .replace("{{title}}", title)
               .replace("{{description}}", desc)
               .replace("{{sibling}}", "none identified")
               .replace("{{date}}", today))

    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(body)
    created = [str(skill_dir / "SKILL.md")]

    if spell_path:
        refs = skill_dir / "references"
        refs.mkdir(exist_ok=True)
        dest = refs / "spell.md"
        shutil.copyfile(spell_path, dest)
        created.append(str(dest))
        print(f"spell copied from {spell_path} -> add 'references/spell.md' to the SKILL.md References list and a 'Promoted from:' line")

    if not a.no_interface:
        agents_dir = skill_dir / "agents"
        agents_dir.mkdir(exist_ok=True)
        iface = interface_text(name, title, desc, a.manual_only, a.short_desc, a.default_prompt)
        (agents_dir / "openai.yaml").write_text(iface)
        created.append(str(agents_dir / "openai.yaml"))

    if a.workspace:
        wtpl = (TPL / "AGENT-WORKSPACE.md.tpl").read_text()
        wbody = (wtpl.replace("{{name}}", name)
                     .replace("{{title}}", title)
                     .replace("{{date}}", today))
        ws_dir.mkdir(parents=True)
        (ws_dir / "README.md").write_text(wbody)
        created.append(str(ws_dir / "README.md"))

    print("created:")
    for c in created:
        print(f"  {c}")
    print(f"next: fill {skill_dir / 'SKILL.md'} then run eggbot_validate.py {name}")


if __name__ == "__main__":
    main()
