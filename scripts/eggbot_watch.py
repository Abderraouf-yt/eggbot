#!/usr/bin/env python3
"""Eggbot watch — polling-watch helper (Minis has no inbound event triggers).

Fetches a source, diffs it against a durable state file, prints only NEW items, updates state.
First run records the baseline (no output noise).

Usage:
  eggbot_watch.py github-issues --repo OWNER/REPO --state FILE [--token-env NAME]
                                 [--include-prs]

Token: read from --token-env (default GITHUB_TOKEN_FINDIACS), falls back to GITHUB_TOKEN.
State: JSON {"repo": ..., "seen": [numbers], "updated": "YYYY-MM-DD"} — keep it under
/var/minis/shared/watches/ (durable, not workspace/).

Exit codes: 0 ok · 2 usage/token missing · 3 fetch failed.
"""
import argparse
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)

def net_gate(host):
    """Network is opt-in: EGGBOT_ALLOW_NETWORK=1 must be set explicitly."""
    if os.environ.get("EGGBOT_ALLOW_NETWORK") == "1":
        return
    die(f"network is off — set EGGBOT_ALLOW_NETWORK=1 to let this script contact {host}", 4)


def gh_get(url, token):
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "eggbot-watch",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser(description="Eggbot polling watch")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("github-issues")
    p.add_argument("--repo", required=True, help="owner/repo")
    p.add_argument("--state", required=True, help="durable JSON state file path")
    p.add_argument("--token-env", default="GITHUB_TOKEN_FINDIACS")
    p.add_argument("--include-prs", action="store_true", help="also report pull requests")
    a = ap.parse_args()
    net_gate("api.github.com")

    token = os.environ.get(a.token_env) or os.environ.get("GITHUB_TOKEN")
    if not token:
        die(f"no token: environment variable {a.token_env} is not set", 2)

    url = f"https://api.github.com/repos/{a.repo}/issues?state=all&sort=created&direction=desc&per_page=50"
    try:
        items = gh_get(url, token)
    except Exception as e:
        die(f"github fetch failed: {e}", 3)

    state_path = Path(a.state)
    first = not state_path.exists()
    state = {"repo": a.repo, "seen": [], "updated": ""}
    if not first:
        try:
            state = json.loads(state_path.read_text())
        except Exception:
            state = {"repo": a.repo, "seen": [], "updated": ""}
    seen = set(state.get("seen", []))
    eligible = [it for it in items if a.include_prs or "pull_request" not in it]

    if first:
        state = {"repo": a.repo, "seen": sorted({it["number"] for it in items}), "updated": date.today().isoformat()}
    else:
        fresh = [it for it in eligible if it["number"] not in seen]
        for it in reversed(fresh):
            kind = "PR" if "pull_request" in it else "issue"
            print(f"#{it['number']} [{kind}] {it.get('title', '')} — {it.get('html_url', '')} ({(it.get('created_at') or '')[:10]})")
        if not fresh:
            print("no new items")
        allnums = sorted(seen | {it["number"] for it in items})
        state = {"repo": a.repo, "seen": allnums[-500:], "updated": date.today().isoformat()}

    state_path.parent.mkdir(parents=True, exist_ok=True)
    # In-place write: os.replace() would delete the old file, which Minis's protected-folder
    # trash confirmation blocks. A corrupt state only re-prints items; it never loses them.
    state_path.write_text(json.dumps(state, indent=2) + "\n")

    if first:
        print(f"baseline recorded: {len(state['seen'])} item(s) on {a.repo}")


if __name__ == "__main__":
    main()
