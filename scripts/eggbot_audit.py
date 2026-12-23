#!/usr/bin/env python3
"""Eggbot environment audit — READ-ONLY.

Lists skills, workspace, shared dirs, mounts, memory, MCP servers, sub-agents,
scheduled tasks, invocable models and device CLIs. Prints names and counts only;
it never reads or prints environment variables, tokens or API keys.

Usage: eggbot_audit.py [keyword] [--json]
"""
import json
import os
import subprocess
import sys
from pathlib import Path

MINIS = Path(os.environ.get("EGGBOT_MINIS_ROOT") or "/var/minis")
SKILLS = MINIS / "skills"
SHARED = MINIS / "shared"
WORKSPACE = MINIS / "workspace"
MEMORY = MINIS / "memory"
MOUNTS = MINIS / "mounts"
BIN = Path("/usr/local/bin")


def run(cmd, timeout=25):
    """Run a read-only CLI, return parsed JSON or raw text ('' on failure)."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        out = p.stdout.strip()
        if not out:
            return None
        try:
            return json.loads(out)
        except Exception:
            return out
    except Exception:
        return None


def skill_entries():
    out = []
    if not SKILLS.is_dir():
        return out
    for d in sorted(SKILLS.iterdir()):
        f = d / "SKILL.md"
        if not (d.is_dir() and f.is_file()):
            continue
        desc = ""
        try:
            for line in f.read_text(errors="replace").splitlines():
                if line.startswith("description:"):
                    desc = line[len("description:"):].strip().strip('"').strip("'")
                    break
        except Exception:
            pass
        out.append({"name": d.name, "description": desc})
    return out


def keyword_matches(keyword, entries):
    kw = keyword.lower()
    hits = []
    for e in entries:
        f = SKILLS / e["name"] / "SKILL.md"
        try:
            text = f.read_text(errors="replace").lower()
        except Exception:
            text = e["description"].lower()
        if kw in e["name"].lower() or kw in text:
            hits.append(e["name"])
    return hits


def parse_mcp():
    data = run(["minis-mcp-cli", "list"])
    servers = []
    if isinstance(data, dict):
        for s in data.get("servers", []):
            target = s.get("target", "")
            item = {
                "name": s.get("name"),
                "transport": s.get("transport"),
                "enabled": s.get("enabled"),
                "alive_flag": s.get("alive"),
            }
            if isinstance(target, str) and target.startswith("/"):
                item["target_exists"] = os.path.exists(target)
            servers.append(item)
    return servers


def parse_subagents():
    data = run(["minis-config", "get", "subagents"])
    info = {"count": 0, "max": None, "agents": []}
    if isinstance(data, dict) and "value" in data:
        try:
            inner = json.loads(data["value"]) if isinstance(data["value"], str) else data["value"]
            info["count"] = inner.get("count", 0)
            info["max"] = inner.get("max")
            for a in inner.get("agents", []):
                info["agents"].append({
                    "name": a.get("name"),
                    "built_in": a.get("built_in", False),
                    "model": a.get("model", ""),
                })
        except Exception:
            pass
    return info


def parse_models():
    data = run(["minis-model-use", "list"])
    models = []
    if isinstance(data, dict):
        for m in data.get("models", []):
            models.append({
                "model_id": m.get("model_id"),
                "instance": m.get("instance_label"),
                "context_window": m.get("context_window"),
            })
    return models


def listdir(p, with_size=False):
    items = []
    if not p.is_dir():
        return items
    for e in sorted(p.iterdir()):
        if with_size and e.is_file():
            items.append({"name": e.name, "bytes": e.stat().st_size})
        else:
            items.append({"name": e.name, "dir": e.is_dir()})
    return items


def parse_charters():
    base = SHARED / "agents"
    out = []
    if base.is_dir():
        for d in sorted(base.iterdir()):
            if d.is_dir() and (d / "charter.md").is_file():
                out.append({"slug": d.name, "charter": True, "memory": (d / "memory.md").is_file()})
    return out


def parse_spells():
    base = SHARED / "spells"
    info = {"total": 0, "promoted": 0, "candidates": 0, "uses": 0}
    if not base.is_dir():
        return info
    skip = {"INDEX.md", "USAGE.md", "AGENTS.md", "CLAUDE.md", "README.md"}
    info["total"] = len([p for p in base.glob("*.md") if p.name not in skip])
    idx = base / "index.json"
    if idx.is_file():
        try:
            spells = json.loads(idx.read_text()).get("spells", {})
            info["promoted"] = sum(1 for v in spells.values() if v.get("status") == "promoted")
            info["candidates"] = sum(1 for v in spells.values()
                                     if int(v.get("uses", 0)) >= 2 and v.get("status") != "promoted")
            info["uses"] = sum(int(v.get("uses", 0)) for v in spells.values())
        except Exception:
            pass
    return info


def parse_mirror():
    src, dst = SKILLS / "eggbot", Path("/root/.agents/skills/eggbot")
    out = {"present": dst.is_dir(), "identical": False}
    if out["present"]:
        r = subprocess.run(["diff", "-rq", str(src), str(dst)], capture_output=True, text=True)
        out["identical"] = r.returncode == 0
    return out


def parse_git():
    out = []
    for p in (SKILLS / "eggbot", SHARED / "agents", SHARED / "spells"):
        if not (p / ".git").exists():
            continue
        def g(*args):
            r = subprocess.run(["git", "-C", str(p), *args], capture_output=True, text=True)
            return r.stdout.strip() if r.returncode == 0 else ""
        dirty = len([x for x in g("status", "--porcelain").splitlines() if x.strip()])
        out.append({"repo": str(p).replace("/var/minis/", ""),
                    "branch": g("rev-parse", "--abbrev-ref", "HEAD"),
                    "dirty": dirty, "head": g("log", "-1", "--oneline")[:70]})
    return out


def collect(keyword=None):
    entries = skill_entries()
    report = {
        "date": subprocess.run(["date", "+%F %H:%M"], capture_output=True, text=True).stdout.strip(),
        "skills": {"count": len(entries), "keyword": keyword, "matches": keyword_matches(keyword, entries) if keyword else []},
        "workspace": listdir(WORKSPACE),
        "shared": [e["name"] for e in listdir(SHARED)],
        "mounts": [e["name"] for e in listdir(MOUNTS)],
        "memory": listdir(MEMORY, with_size=True),
        "mcp": parse_mcp(),
        "subagents": parse_subagents(),
        "charters": parse_charters(),
        "spells": parse_spells(),
        "mirror": parse_mirror(),
        "git": parse_git(),
        "scheduled": None,
        "models": parse_models(),
        "device_clis": sorted([n for n in (os.listdir(BIN) if BIN.is_dir() else []) if n.startswith("android-") or n.startswith("minis-")]),
    }
    sched = run(["minis-scheduled", "list"])
    if isinstance(sched, dict):
        report["scheduled"] = sched.get("count", len(sched.get("tasks", [])))
    return report


def render_text(r):
    L = []
    L.append(f"# eggbot audit — {r['date']}")
    L.append("")
    L.append(f"## skills ({r['skills']['count']} in /var/minis/skills)")
    if r["skills"]["keyword"]:
        m = r["skills"]["matches"]
        L.append(f"keyword '{r['skills']['keyword']}': " + (", ".join(m) if m else "no match"))
    L.append("")
    L.append("## workspace (/var/minis/workspace)")
    ws = r["workspace"]
    L.append(("EMPTY — evicted between sessions (scratch only)" if not ws else ", ".join(e["name"] for e in ws)))
    L.append("")
    L.append(f"## shared ({len(r['shared'])})")
    L.append(", ".join(r["shared"]) if r["shared"] else "—")
    L.append("")
    L.append("## mounts")
    L.append(", ".join(r["mounts"]) if r["mounts"] else "—")
    L.append("")
    L.append("## memory")
    L.append(", ".join(f"{m['name']} ({m.get('bytes', '?')}B)" if "bytes" in m else m["name"] for m in r["memory"]) or "—")
    L.append("")
    L.append("## mcp")
    for s in r["mcp"]:
        bits = [f"{s['name']} [{s['transport']}]"]
        if s.get("target_exists") is False:
            bits.append("target MISSING")
        L.append("- " + " ".join(bits))
    L.append("note: alive:false in the list is a stale flag — test with a real call.")
    L.append("")
    L.append(f"## subagents ({r['subagents']['count']}/{r['subagents']['max']})")
    for a in r["subagents"]["agents"]:
        L.append(f"- {a['name']}" + (" (built-in)" if a["built_in"] else "") + (f" — {a['model']}" if a["model"] else ""))
    L.append("")
    L.append(f"## charters ({len(r.get('charters', []))})")
    L.append(", ".join(c["slug"] + ("" if c.get("memory") else " (no memory.md)") for c in r.get("charters", [])) or "—")
    L.append("")
    sp = r.get("spells", {})
    L.append(f"## spells ({sp.get('total', 0)}) — promoted {sp.get('promoted', 0)}, candidates {sp.get('candidates', 0)}, uses {sp.get('uses', 0)}")
    L.append("")
    mi = r.get("mirror", {})
    L.append(f"## mirror — present {mi.get('present')}, identical {mi.get('identical')}")
    L.append("")
    L.append("## git")
    for g in r.get("git", []):
        L.append(f"- {g['repo']} [{g['branch']}] dirty={g['dirty']} · {g['head']}")
    if not r.get("git"):
        L.append("—")
    L.append("")
    L.append(f"## scheduled tasks: {r['scheduled'] if r['scheduled'] is not None else 'unknown'}")
    L.append("")
    L.append("## models invocable via minis-model-use")
    for m in r["models"]:
        L.append(f"- {m['model_id']} ({m['instance']}, ctx {m['context_window']})")
    if not r["models"]:
        L.append("- none")
    L.append("")
    L.append("## device / platform CLIs")
    L.append(", ".join(r["device_clis"]) if r["device_clis"] else "—")
    return "\n".join(L)


def main():
    args = [a for a in sys.argv[1:]]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]
    keyword = args[0] if args else None
    report = collect(keyword)
    if as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(render_text(report))


if __name__ == "__main__":
    main()
