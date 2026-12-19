#!/usr/bin/env python3
"""Eggbot validate — mechanical check of a SKILL.md against the Minis contract.

Usage: eggbot_validate.py <name|/path/to/skill-dir> [--skill-root DIR]
Exit 0 = PASS (warnings allowed), 1 = FAIL.
"""
import argparse
import re
import sys
from pathlib import Path

FORBIDDEN_KEYS = ("disable-model-invocation", "hooks", "argument-hint")
REF_RE = re.compile(r"(?<![\w/.-])((?:references|scripts|templates|assets|examples)/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+)")
KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):\s?(.*)$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--skill-root", default="/var/minis/skills")
    a = ap.parse_args()

    t = a.target
    d = Path(t) if ("/" in t) else Path(a.skill_root) / t
    fails, warns, oks = [], [], []

    def ok(m): oks.append(m)
    def warn(m): warns.append(m)
    def fail(m): fails.append(m)

    if not d.is_dir():
        fail(f"skill dir not found: {d}")
        report(fails, warns, oks)
    skill = d / "SKILL.md"
    if not skill.is_file():
        fail(f"missing SKILL.md in {d}")
        report(fails, warns, oks)

    text = skill.read_text(errors="replace")
    lines = text.splitlines()

    # line count
    if len(lines) > 500:
        fail(f"SKILL.md is {len(lines)} lines (max 500) — move depth into references/")
    else:
        ok(f"length {len(lines)} lines (≤500)")

    # frontmatter
    fm = {}
    if not lines or lines[0].strip() != "---":
        fail("SKILL.md must start with a --- frontmatter block")
    else:
        end = None
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                end = i
                break
        if end is None:
            fail("frontmatter is not closed with ---")
        else:
            for i in range(1, end):
                line = lines[i]
                m = KEY_RE.match(line)
                if m:
                    fm[m.group(1)] = (m.group(2), i)
                elif line.strip() and not line.startswith((" ", "\t")):
                    warn(f"frontmatter line {i + 1} not understood: {line[:60]}")

    if "name" not in fm:
        fail("frontmatter missing 'name:'")
    else:
        nm = fm["name"][0].strip().strip('"').strip("'")
        if nm != d.name:
            fail(f"name '{nm}' does not match folder '{d.name}'")
        elif not re.match(r"^[a-z][a-z0-9-]{1,27}$", nm):
            warn(f"name '{nm}' is not lowercase kebab ≤28 chars")
        else:
            ok(f"name matches folder: {nm}")

    if "description" not in fm:
        fail("frontmatter missing 'description:'")
    else:
        raw, idx = fm["description"]
        val = raw.strip()
        if val in (">", "|", ">-", "|-", ">+", "|+") or val == "":
            fail("description must be a single-line value (multi-line YAML blocks break Minis parsing)")
        else:
            if idx + 1 < len(lines) and lines[idx + 1].startswith((" ", "\t")):
                fail("description appears to continue on the next line — Minis needs one physical line")
            sval = val.strip('"').strip("'")
            if len(sval) > 1024:
                fail(f"description is {len(sval)} chars (max 1024)")
            else:
                ok(f"description single-line, {len(sval)} chars (≤1024)")
            if "use when" not in sval.lower() and "use this" not in sval.lower() and "trigger" not in sval.lower():
                warn("description has no obvious 'Use when…' trigger phrase")

    for k in FORBIDDEN_KEYS:
        if k in fm:
            fail(f"forbidden frontmatter key '{k}' — not supported by Minis")

    # unresolved markers in body
    if "TODO" in text:
        warn("contains 'TODO' — replace all placeholders before shipping")
    if "{{" in text and "}}" in text:
        warn("contains '{{…}}' template placeholders — replace before shipping")

    # referenced local files
    refs = sorted(set(REF_RE.findall(text)))
    missing = [r for r in refs if not (d / r).exists()]
    for r in missing:
        warn(f"referenced file not found: {r}")
    if refs and not missing:
        ok(f"{len(refs)} referenced file(s) present")

    # optional Codex interface metadata: agents/openai.yaml
    oy = d / "agents" / "openai.yaml"
    if oy.is_file():
        try:
            import yaml
        except ImportError:
            warn("PyYAML not available — skipped agents/openai.yaml checks")
            yaml = None
        if yaml is not None:
            try:
                data = yaml.safe_load(oy.read_text()) or {}
            except Exception as e:
                fail(f"agents/openai.yaml does not parse: {e}")
                data = None
            if data is not None and not isinstance(data, dict):
                fail("agents/openai.yaml is not a YAML mapping")
            elif data is not None:
                unknown = set(data) - {"interface", "dependencies", "policy"}
                if unknown:
                    warn(f"agents/openai.yaml unknown top-level keys: {', '.join(sorted(unknown))}")
                iface = data.get("interface") or {}
                if not isinstance(iface, dict):
                    fail("agents/openai.yaml: interface must be a mapping")
                else:
                    dn = iface.get("display_name")
                    sd = iface.get("short_description")
                    dp = iface.get("default_prompt")
                    if dn is not None:
                        if not isinstance(dn, str):
                            fail("interface.display_name must be a string")
                        elif len(dn) > 64:
                            fail(f"interface.display_name is {len(dn)} chars (max 64)")
                        else:
                            ok(f"interface.display_name: {dn}")
                    if sd is not None and (not isinstance(sd, str) or len(sd) > 1024):
                        fail("interface.short_description must be a string ≤1024 chars")
                    if dp is not None and (not isinstance(dp, str) or len(dp) > 1024):
                        fail("interface.default_prompt must be a string ≤1024 chars")
                    for k in ("icon_small", "icon_large"):
                        p = iface.get(k)
                        if p is not None and (not isinstance(p, str) or not (d / p).exists()):
                            fail(f"interface.{k} path not found: {p}")
                    bc = iface.get("brand_color")
                    if bc is not None and not (isinstance(bc, str) and re.match(r"^#?[0-9A-Fa-f]{3,8}$", bc.strip())):
                        warn(f"interface.brand_color unusual value: {bc!r}")
                pol = data.get("policy") or {}
                if not isinstance(pol, dict):
                    fail("agents/openai.yaml: policy must be a mapping")
                elif "allow_implicit_invocation" in pol and not isinstance(pol["allow_implicit_invocation"], bool):
                    fail("policy.allow_implicit_invocation must be true or false")
                ok("agents/openai.yaml parsed")

    report(fails, warns, oks)


def report(fails, warns, oks):
    for m in oks:
        print(f"[ok]   {m}")
    for m in warns:
        print(f"[warn] {m}")
    for m in fails:
        print(f"[FAIL] {m}")
    if fails:
        print(f"\nFAIL — {len(fails)} error(s), {len(warns)} warning(s)")
        sys.exit(1)
    print(f"\nPASS — 0 errors, {len(warns)} warning(s)")
    sys.exit(0)


if __name__ == "__main__":
    main()
