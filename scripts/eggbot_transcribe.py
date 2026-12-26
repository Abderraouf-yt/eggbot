#!/usr/bin/env python3
"""Eggbot transcribe — speech-to-text via Cloudflare Workers AI Whisper.

Bridges the missing Voice Input: no ffmpeg, no app model needed — the audio bytes go straight to
Cloudflare Workers AI (`@cf/openai/whisper`) with the account API token.

Usage:
  eggbot_transcribe.py <audio-or-video-file> [--out DIR] [--name SLUG] [--model @cf/openai/whisper]
  eggbot_transcribe.py --url <url> [--out DIR] [--name SLUG]     # yt-dlp bestaudio first

Env: EGGBOT_ALLOW_NETWORK=1 (required) · CLOUDFLARE_API_TOKEN (required) · CLOUDFLARE_ACCOUNT_ID (default: the Findiacs account).
Output: <out>/<slug>.md — default out /var/minis/workspace/eggbot-clip
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

DEFAULT_OUT = "/var/minis/workspace/eggbot-clip"
DEFAULT_ACCOUNT = "8cf05997dc91884840bfce82e68592a7"
DEFAULT_MODEL = "@cf/openai/whisper"
MEDIA_EXT = {".mp4", ".mov", ".mkv", ".webm", ".mp3", ".m4a", ".wav", ".ogg", ".opus", ".flac", ".aac"}


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)

def net_gate(host):
    """Network is opt-in: EGGBOT_ALLOW_NETWORK=1 must be set explicitly."""
    if os.environ.get("EGGBOT_ALLOW_NETWORK") == "1":
        return
    die(f"network is off — set EGGBOT_ALLOW_NETWORK=1 to let this script contact {host}", 4)


def slugify(s):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:48] or "clip"


def whisper(path, token, account, model):
    data = Path(path).read_bytes()
    if len(data) > 100 * 1024 * 1024:
        die(f"audio too large ({len(data)//1024//1024} MB > 100 MB)", 2)
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}"
    req = urllib.request.Request(url, data=data, method="POST", headers={
        "Authorization": "Bearer " + token,
        "Content-Type": "application/octet-stream",
        "User-Agent": "eggbot-transcribe/1.0",
    })
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.load(r)
    if not d.get("success"):
        die(f"Cloudflare AI error: {str(d.get('errors'))[:300]}", 3)
    return ((d.get("result") or {}).get("text") or "").strip()


def main():
    ap = argparse.ArgumentParser(description="Eggbot transcribe — Cloudflare Workers AI Whisper")
    ap.add_argument("source", nargs="?", help="local audio/video file")
    ap.add_argument("--url", default="", help="download bestaudio with yt-dlp first")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--name", default="")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    a = ap.parse_args()
    net_gate("api.cloudflare.com")

    token = os.environ.get("CLOUDFLARE_API_TOKEN", "")
    if not token:
        die("CLOUDFLARE_API_TOKEN is not set", 2)
    account = os.environ.get("CLOUDFLARE_ACCOUNT_ID", DEFAULT_ACCOUNT)

    tmp = None
    try:
        if a.url:
            tmp = Path(tempfile.mkdtemp(prefix="eggbot-transcribe-"))
            r = subprocess.run(["yt-dlp", "--no-playlist", "-f", "bestaudio/best",
                                "-o", str(tmp / "%(title)s.%(ext)s"), a.url],
                               capture_output=True, text=True, timeout=240)
            files = [f for f in tmp.iterdir() if f.suffix.lower() in MEDIA_EXT and f.stat().st_size > 0]
            if not files:
                tail = (r.stderr or "").strip().splitlines()[-1] if r.stderr else "no output"
                die(f"yt-dlp produced no audio ({tail[:200]})", 3)
            src = files[0]
            slug = slugify(a.name or src.stem)
            source_label = a.url
        else:
            if not a.source or not Path(a.source).is_file():
                die("give a local audio/video file or --url <url>", 2)
            src = Path(a.source)
            slug = slugify(a.name or src.stem)
            source_label = str(src)

        text = whisper(src, token, account, a.model)
        if not text:
            die("whisper returned empty text", 3)

        out_dir = Path(a.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"{slug}.md"
        n = 2
        while out.exists():
            out = out_dir / f"{slug}-v{n}.md"
            n += 1
        out.write_text(f"# Clip transcript — {slug}\n\n- source: {source_label}\n"
                       f"- ingested: {date.today().isoformat()}\n- method: cloudflare-whisper ({a.model})\n\n---\n\n{text}\n")
        print(f"transcript: {out}\nchars: {len(text)} | method: cloudflare-whisper")
    finally:
        if tmp is not None:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
