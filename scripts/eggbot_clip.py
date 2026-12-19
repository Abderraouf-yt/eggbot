#!/usr/bin/env python3
"""Eggbot clip ingest — turn a clip URL or local caption/media file into a transcript.

Captions first (yt-dlp --skip-download --write-auto-subs): cheap, no video download, no ASR.
Fallback: audio download + `android-speech` (only works if a Voice Input model is configured
in Settings > Model Groups; otherwise the error is reported, nothing is faked).

Output: <out>/<slug>.md  (default out: /var/minis/workspace/eggbot-clip)

Usage:
  eggbot_clip.py <url|file> [--out DIR] [--langs "en.*,fr.*,ar.*"] [--name SLUG]
                 [--allow-audio] [--language en-US]
"""
import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

DEFAULT_OUT = "/var/minis/workspace/eggbot-clip"
MEDIA_EXT = {".mp4", ".mov", ".mkv", ".webm", ".mp3", ".m4a", ".wav", ".ogg", ".opus", ".flac", ".aac"}
CAPTION_EXT = {".vtt", ".srt"}


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


def slugify(s):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:48] or "clip"


def vtt_to_text(raw):
    out, seen = [], set()
    for line in raw.splitlines():
        s = line.strip()
        if not s or s == "WEBVTT" or s.startswith(("NOTE", "Kind:", "Language:", "STYLE")):
            continue
        if "-->" in s or s.isdigit():
            continue
        s = html.unescape(re.sub(r"<[^>]+>", "", s))
        s = " ".join(s.split())
        if not s or s in seen:
            continue
        seen.add(s)
        out.append(s)
    return " ".join(out)


def srt_to_text(raw):
    out, seen = [], set()
    for line in raw.splitlines():
        s = line.strip()
        if not s or "-->" in s or s.isdigit():
            continue
        s = html.unescape(re.sub(r"<[^>]+>", "", s))
        s = " ".join(s.split())
        if not s or s in seen:
            continue
        seen.add(s)
        out.append(s)
    return " ".join(out)


def caption_to_text(path):
    raw = Path(path).read_text(errors="replace")
    return vtt_to_text(raw) if path.endswith(".vtt") else srt_to_text(raw)


def run(cmd, timeout=180):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired:
        return None


def write_result(out_dir, slug, source, method, text):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{slug}.md"
    n = 2
    while path.exists():
        path = out_dir / f"{slug}-v{n}.md"
        n += 1
    body = (f"# Clip transcript — {slug}\n\n"
            f"- source: {source}\n"
            f"- ingested: {date.today().isoformat()}\n"
            f"- method: {method}\n\n---\n\n{text.strip()}\n")
    path.write_text(body)
    return path


def transcribe_audio(audio_path, language, duration=60):
    """Try android-speech transcribe on a file. Returns (text, error)."""
    cmd = ["android-speech", "transcribe", "--source", str(audio_path), "--engine", "auto",
           "--duration", str(int(duration)), "--compact"]
    if language:
        cmd += ["--language", language]
    r = run(cmd, timeout=180)
    if r is None:
        return None, "android-speech not runnable"
    try:
        data = json.loads(r.stdout.strip() or "{}")
    except Exception:
        return None, (r.stdout.strip() or r.stderr.strip() or "no output")[:400]
    if data.get("ok"):
        d = data.get("data") or {}
        text = d.get("text") or d.get("transcript") or ""
        if text.strip():
            return text.strip(), None
        return None, "speech recognizer returned empty text"
    err = data.get("error") or {}
    return None, f"{err.get('code', 'error')}: {err.get('message', 'unknown')}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="clip URL or local file (.vtt/.srt/.txt/media)")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--langs", default="en.*,fr.*,ar.*", help="yt-dlp subtitle languages pattern")
    ap.add_argument("--name", default="", help="slug for the output file")
    ap.add_argument("--allow-audio", action="store_true", help="if no captions: download audio and try speech-to-text")
    ap.add_argument("--language", default="en-US", help="BCP47 locale for speech-to-text fallback")
    a = ap.parse_args()

    src = a.source.strip()
    out_dir = Path(a.out)

    # --- local caption/text file ---
    if not re.match(r"^https?://", src):
        p = Path(src).expanduser()
        if not p.is_file():
            die(f"file not found: {p}", 2)
        ext = p.suffix.lower()
        slug = slugify(a.name or p.stem)
        if ext in CAPTION_EXT:
            text = caption_to_text(str(p))
            method = f"local {ext[1:]}"
        elif ext in {".txt", ".md"}:
            text = p.read_text(errors="replace")
            method = "local text"
        elif ext in MEDIA_EXT:
            text, err = transcribe_audio(p, a.language, 60)
            if not text:
                die(f"speech-to-text unavailable for {p.name}: {err}\n"
                    f"Fix: provide a .vtt/.srt/.txt transcript, or configure a Voice Input model "
                    f"(Settings > Model Groups > Voice Input) so `android-speech --engine provider` works.", 3)
            method = "android-speech"
        else:
            die(f"unsupported file type '{ext}' — pass .vtt/.srt/.txt or media", 2)
        if not text.strip():
            die("transcript came out empty", 3)
        out = write_result(out_dir, slug, p, method, text)
        print(f"transcript: {out}\nchars: {len(text)} | method: {method}")
        return

    # --- URL: captions first ---
    if not shutil.which("yt-dlp"):
        die("yt-dlp is not installed (pip install --break-system-packages yt-dlp).", 2)
    tmp = Path(tempfile.mkdtemp(prefix="eggbot-clip-"))
    slug = slugify(a.name or "clip")
    try:
        meta = run(["yt-dlp", "--no-playlist", "--skip-download",
                    "--print", "%(title)s\t%(duration)s\t%(id)s", src], timeout=120)
        title, duration, vid = "", None, ""
        if meta is not None and meta.returncode == 0 and meta.stdout.strip():
            parts = meta.stdout.strip().split("\t")
            if len(parts) >= 3:
                title, duration, vid = parts[0], parts[1], parts[2]
        if a.name:
            slug = slugify(a.name)
        elif title:
            slug = slugify(title)
        elif vid:
            slug = slugify(vid)

        caps_run = run(["yt-dlp", "--no-playlist", "--skip-download", "--write-subs", "--write-auto-subs",
                        "--sub-langs", a.langs, "--sub-format", "vtt/srt/best",
                        "-o", str(tmp / "%(id)s.%(ext)s"), src], timeout=240)
        caps = sorted([f for f in tmp.iterdir() if f.suffix.lower() in CAPTION_EXT],
                      key=lambda f: f.stat().st_size, reverse=True)
        text, method = "", ""
        if caps:
            text = caption_to_text(str(caps[0]))
            method = f"yt-dlp captions ({caps[0].name})"
        if text.strip():
            out = write_result(out_dir, slug, src, method, text)
            print(f"transcript: {out}\nchars: {len(text)} | method: {method}")
            return

        # --- no captions: optional audio fallback ---
        err_tail = ((caps_run.stderr if caps_run is not None else "") or "").strip()
        if "429" in err_tail or "Too Many Requests" in err_tail:
            die("YouTube rate-limited the caption fetch (HTTP 429) — wait a bit and retry, or supply a transcript.", 3)
        if not a.allow_audio:
            die("no captions found for this URL. Re-run with --allow-audio to download audio and try "
                "speech-to-text (needs a configured Voice Input model), or supply a transcript.", 3)
        try:
            dur = float(duration) if duration not in (None, "NA", "", "None") else 0
        except Exception:
            dur = 0
        if dur > 60:
            die(f"no captions; audio is {dur:.0f}s (>60s speech-to-text limit without ffmpeg chunking here). "
                f"Supply a transcript or a shorter clip.", 3)
        run(["yt-dlp", "--no-playlist", "-f", "bestaudio/best", "-o", str(tmp / "%(id)s.%(ext)s"), src], timeout=300)
        audio = next((f for f in tmp.iterdir() if f.suffix.lower() in MEDIA_EXT), None)
        if not audio:
            die("audio download failed (yt-dlp produced no audio file).", 3)
        text, err = transcribe_audio(audio, a.language, max(10, int(dur or 60)))
        if not text:
            die(f"no captions; speech-to-text unavailable: {err}\n"
                f"Fix: configure a Voice Input model (Settings > Model Groups > Voice Input) and re-run, "
                f"or supply a transcript.", 3)
        out = write_result(out_dir, slug, src, "android-speech", text)
        print(f"transcript: {out}\nchars: {len(text)} | method: android-speech (title: {title or vid})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
