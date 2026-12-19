#!/usr/bin/env python3
"""Eggbot forge — the one-command Forge pipeline (mechanical part).

Runs, in order:
  1. Environment audit (read-only) + collision check against the existing skills
  2. Interview reminders (what you still have to ask the user)
  3. Scaffold a new skill folder (refuses to overwrite)
  4. Validate it (Minis SKILL.md contract)
  5. Handover checklist

The creative part (writing SKILL.md / references / scripts) stays with the agent.
After filling the files, run:  sh /var/minis/skills/eggbot/tests/smoke.sh

Usage:
  eggbot_forge.py <name> --title "<Title>" --desc "<one-line description>" [--keyword K]
                   [--workspace] [--spell FILE] [--manual-only] [--root DIR]
  eggbot_forge.py <name> --check-only [--keyword K]   # audit + collision check only
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run_json(cmd):
    r = subprocess.run([sys.executable] + cmd, capture_output=True, text=True, timeout=120)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {"raw": (r.stdout or r.stderr or "")[:300]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--title", default="")
    ap.add_argument("--desc", default="")
    ap.add_argument("--keyword", default="")
    ap.add_argument("--workspace", action="store_true")
    ap.add_argument("--spell", default="")
    ap.add_argument("--manual-only", action="store_true")
    ap.add_argument("--root", default="")
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args()

    kw = a.keyword or a.name.replace("-", " ")
    audit = run_json([str(HERE / "eggbot_audit.py"), kw, "--json"])
    skills = (audit.get("skills") or {})
    matches = skills.get("matches") or []
    print("1) AUDIT")
    print(f"   skills: {skills.get('count', '?')} | collision check '{kw}': {len(matches)} match(es)")
    for m in matches[:8]:
        print(f"   - {m}")
    if matches:
        print("   -> read the matches first; if one covers >=60% of the job, propose extending it instead.")
    print("2) INTERVIEW (max 4 questions, ask only what changes the build)")
    for q in ("job-to-be-done + trigger phrase?", "inputs / outputs?",
              "tools + hard constraints (what it must never do)?", "how do we know it worked (acceptance check)?"):
        print("   - " + q)
    if a.check_only:
        return

    root = ["--root", a.root] if a.root else []
    print("3) SCAFFOLD")
    cmd = [sys.executable, str(HERE / "eggbot_scaffold.py"), a.name,
           "--title", a.title or a.name.replace("-", " ").title(), "--desc", a.desc or "TODO one-line description"]
    if a.workspace:
        cmd.append("--workspace")
    if a.spell:
        cmd += ["--spell", a.spell]
    if a.manual_only:
        cmd.append("--manual-only")
    cmd += (["--skill-root", a.root] if a.root else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    print((r.stdout or r.stderr).strip()[:1200])
    if r.returncode != 0:
        print(f"scaffold failed (exit {r.returncode}) — choose another name or ask the user to extend the existing one.")
        sys.exit(r.returncode)

    print("4) VALIDATE")
    v = subprocess.run([sys.executable, str(HERE / "eggbot_validate.py"), str(Path(a.root) / a.name) if a.root else a.name,
                        *( ["--skill-root", a.root] if a.root else [] )], capture_output=True, text=True)
    print(v.stdout.strip()[-600:])
    print("5) HANDOVER CHECKLIST")
    print("   [ ] fill SKILL.md (workflow, rules, verification, references index)")
    print("   [ ] add scripts/references/templates only where they earn their place; test every script on a fixture")
    print("   [ ] re-run eggbot_validate.py <name> until PASS with 0 TODO")
    print("   [ ] run tests/smoke.sh (must print SMOKE PASS)")
    print("   [ ] hand over: path, invocation phrase, one example prompt, validation evidence")


if __name__ == "__main__":
    main()
