#!/usr/bin/env python3
"""Eggbot inbox — read events from the egg-inbox Cloudflare Worker (event-trigger bridge).

Cloudflare Worker: /var/minis/shared/projects/egg-inbox (POST /hook/<source> stores events in KV;
hourly cron heartbeat). Minis has no inbound webhooks — this is the bridge: external services
(GitHub webhooks, Zapier, cron jobs…) POST to the Worker; this script polls it from a scheduled
task and prints only NEW events.

Usage:
  eggbot_inbox.py --url https://egg-inbox.findiacs.workers.dev \
                  --key-file /var/minis/shared/projects/egg-inbox/.egg-key \
                  --state /var/minis/shared/watches/egg-inbox.json [--limit 20]
  eggbot_inbox.py --url … --ping        print the worker status and exit

Exit codes: 0 ok · 2 usage/key missing · 3 fetch failed.
"""
import argparse
import json
import os
import re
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


def get_json(url, key, timeout=30):
    req = urllib.request.Request(url, headers={
        "x-egg-key": key,
        "Accept": "application/json",
        "User-Agent": "eggbot-inbox/1.0",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser(description="Eggbot inbox reader (Cloudflare Worker bridge)")
    ap.add_argument("--url", required=True)
    ap.add_argument("--key-file", default="")
    ap.add_argument("--state", default="")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--ping", action="store_true")
    a = ap.parse_args()
    net_gate(a.url)

    key = ""
    if a.key_file:
        p = Path(a.key_file)
        if not p.is_file():
            die(f"key file not found: {p}", 2)
        key = p.read_text().strip()
    base = a.url.rstrip("/")

    if a.ping:
        try:
            print(json.dumps(get_json(base + "/", key), indent=2))
        except Exception as e:
            die(f"ping failed: {e}", 3)
        return

    if not a.state:
        die("--state FILE is required (durable path, e.g. /var/minis/shared/watches/egg-inbox.json)", 2)

    try:
        data = get_json(f"{base}/events?limit={a.limit}", key)
    except Exception as e:
        die(f"fetch failed: {e}", 3)

    events = sorted(data.get("events", []), key=lambda e: e.get("key", ""))
    state_path = Path(a.state)
    first = not state_path.exists()
    state = {"seen": [], "updated": ""}
    if not first:
        try:
            state = json.loads(state_path.read_text())
        except Exception:
            pass
    seen = set(state.get("seen", []))

    if first:
        state = {"seen": [e.get("key") for e in events], "updated": date.today().isoformat()}
        print(f"inbox baseline: {len(events)} event(s)")
    else:
        fresh = [e for e in events if e.get("key") not in seen]
        for e in fresh:
            preview = str(e.get("preview", "")).replace("\n", " ")[:280]
            preview = re.sub(r"([?&]key=)[^&\s\"'<>]+", r"\1[redacted]", preview)
            preview = re.sub(r'("key"\s*:\s*")[^"]+', r"\1[redacted]", preview)
            print(f"- {e.get('receivedAt', '')} [{e.get('source', '?')}] {preview}")
        if not fresh:
            print("no new inbox events")
        keys = sorted(seen | {e.get("key") for e in events if e.get("key")})
        state = {"seen": keys[-500:], "updated": date.today().isoformat()}

    state_path.parent.mkdir(parents=True, exist_ok=True)
    # In-place write: os.replace() would delete the old file, which Minis's protected-folder
    # trash confirmation blocks. A corrupt state only re-prints items; it never loses them.
    state_path.write_text(json.dumps(state, indent=2) + "\n")


if __name__ == "__main__":
    main()
