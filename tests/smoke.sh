#!/bin/sh
# Eggbot smoke tests — usage: sh tests/smoke.sh
set -e
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() { echo "SMOKE FAIL: $1" >&2; exit 1; }

# 1. syntax of every script (ast.parse — no __pycache__ writes)
python3 - "$SKILL_DIR"/scripts/*.py <<'EOF'
import ast, sys
for f in sys.argv[1:]:
    ast.parse(open(f, encoding="utf-8").read(), filename=f)
EOF
echo "[ok] syntax"

# 2. eggbot validates themselves
python3 "$SKILL_DIR/scripts/eggbot_validate.py" "$SKILL_DIR" >/dev/null || fail "eggbot validator"
echo "[ok] eggbot validator"

# 3. scaffold with spell copy + workspace + interface metadata
printf '# Spell: smoke\n\n**Cast when:** smoke testing.\n' > "$TMP/spell.md"
python3 "$SKILL_DIR/scripts/eggbot_scaffold.py" smoke-test --title "Smoke Test" \
  --desc "Smoke test skill for the test harness. Use when testing." \
  --spell "$TMP/spell.md" --workspace \
  --skill-root "$TMP/skills" --agents-root "$TMP/agents" >/dev/null
[ -f "$TMP/skills/smoke-test/agents/openai.yaml" ] || fail "agents/openai.yaml missing"
[ -f "$TMP/skills/smoke-test/references/spell.md" ] || fail "spell copy missing"
[ -f "$TMP/agents/smoke-test/README.md" ] || fail "workspace README missing"
python3 "$SKILL_DIR/scripts/eggbot_validate.py" "$TMP/skills/smoke-test" >/dev/null || fail "scaffold output validator"
echo "[ok] scaffold + interface + spell + workspace"

# 4. collision refusal = exit 2, nothing overwritten
set +e
python3 "$SKILL_DIR/scripts/eggbot_scaffold.py" smoke-test --skill-root "$TMP/skills" >/dev/null 2>&1
rc=$?
set -e
[ "$rc" = 2 ] || fail "collision refusal exit was $rc (want 2)"
echo "[ok] collision refusal"

# 5. validator rejects a 70-char display_name
python3 "$SKILL_DIR/scripts/eggbot_scaffold.py" bad-iface --desc "Bad interface name test. Use when testing." \
  --skill-root "$TMP/skills" >/dev/null
python3 - "$TMP/skills/bad-iface/agents/openai.yaml" <<'EOF'
import sys
p = sys.argv[1]
open(p, "w").write('interface:\n  display_name: "' + "X" * 70 + '"\n')
EOF
set +e
python3 "$SKILL_DIR/scripts/eggbot_validate.py" "$TMP/skills/bad-iface" >/dev/null 2>&1
rc=$?
set -e
[ "$rc" = 1 ] || fail "bad interface should fail validation (exit $rc)"
echo "[ok] validator negative case"

# 6. clip ingest parses VTT + decodes entities + dedupes
printf 'WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nhello &amp; welcome\n\n00:00:01.000 --> 00:00:02.000\nhello &amp; welcome\n' > "$TMP/x.vtt"
python3 "$SKILL_DIR/scripts/eggbot_clip.py" "$TMP/x.vtt" --out "$TMP/clip" --name smoke >/dev/null
grep -q 'hello & welcome' "$TMP/clip/smoke.md" || fail "clip parse/unescape"
[ "$(grep -o 'hello & welcome' "$TMP/clip/smoke.md" | wc -l | tr -d ' ')" = "1" ] || fail "clip dedupe"
echo "[ok] clip vtt parse"

# 7. spellbook ledger: add → use ×2 → stats flags candidate → promote
mkdir -p "$TMP/spells"
printf '# Spell: smoke-spell\n\n**Cast when:** testing.\n' > "$TMP/spells/smoke-spell.md"
python3 "$SKILL_DIR/scripts/eggbot_spells.py" --root "$TMP/spells" add smoke-spell --cast-when "testing" >/dev/null
python3 "$SKILL_DIR/scripts/eggbot_spells.py" --root "$TMP/spells" use smoke-spell --note first >/dev/null
python3 "$SKILL_DIR/scripts/eggbot_spells.py" --root "$TMP/spells" use smoke-spell --note second >/dev/null
python3 "$SKILL_DIR/scripts/eggbot_spells.py" --root "$TMP/spells" stats | grep -q 'candidate: smoke-spell' || fail "spell stats candidate"
[ -f "$TMP/spells/INDEX.md" ] || fail "INDEX.md not rendered"
[ -f "$TMP/spells/USAGE.md" ] || fail "USAGE.md not written"
echo "[ok] spellbook ledger"

# 8. audit --json is valid and complete
python3 "$SKILL_DIR/scripts/eggbot_audit.py" --json > "$TMP/audit.json"
python3 - "$TMP/audit.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
assert d["skills"]["count"] > 0, "skills count"
assert isinstance(d["mcp"], list) and isinstance(d["subagents"]["agents"], list)
assert isinstance(d["charters"], list) and isinstance(d["spells"], dict), "charters/spells missing"
assert isinstance(d["mirror"], dict) and "identical" in d["mirror"], "mirror missing"
assert isinstance(d["git"], list), "git missing"
print(f"[ok] audit json (skills={d['skills']['count']}, subagents={d['subagents']['count']}, charters={len(d['charters'])}, spells={d['spells'].get('total', 0)}, git={len(d['git'])})")
EOF

# 9. specialist builder: charter + memory + payload, collision refusal
python3 "$SKILL_DIR/scripts/eggbot_specialist.py" smoke-spec --name "Smoke Spec" --desc "Smoke test specialist." \
  --mission "Run the smoke checks." --root "$TMP/spec-agents" >/dev/null
[ -f "$TMP/spec-agents/smoke-spec/charter.md" ] || fail "specialist charter missing"
[ -f "$TMP/spec-agents/smoke-spec/memory.md" ] || fail "specialist memory missing"
python3 - "$TMP/spec-agents/smoke-spec/subagent.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
assert d["name"] == "Smoke Spec" and len(d["description"]) <= 200 and len(d["instructions"]) <= 4000
assert "charter.md" in d["instructions"] and "memory.md" in d["instructions"]
EOF
set +e
python3 "$SKILL_DIR/scripts/eggbot_specialist.py" smoke-spec --name "Smoke Spec" --desc x --mission y --root "$TMP/spec-agents" >/dev/null 2>&1
rc=$?
set -e
[ "$rc" = 2 ] || fail "specialist collision exit was $rc (want 2)"
echo "[ok] specialist builder"

# 10. watch helper responds to --help
python3 "$SKILL_DIR/scripts/eggbot_watch.py" --help >/dev/null || fail "watch help"
echo "[ok] watch helper"

# 11. inbox + transcribe helpers respond to --help
python3 "$SKILL_DIR/scripts/eggbot_inbox.py" --help >/dev/null || fail "inbox help"
python3 "$SKILL_DIR/scripts/eggbot_transcribe.py" --help >/dev/null || fail "transcribe help"
echo "[ok] inbox + transcribe helpers"

# 12. network gate: refused without the opt-in; with it, reaches the fetch (no crash)
set +e
EGGBOT_ALLOW_NETWORK= python3 "$SKILL_DIR/scripts/eggbot_inbox.py" --url http://127.0.0.1:9 --state "$TMP/inbox.json" >/dev/null 2>&1
rc=$?
set -e
[ "$rc" = 4 ] || fail "inbox gate exit was $rc (want 4)"

set +e
out=$(EGGBOT_ALLOW_NETWORK=1 python3 "$SKILL_DIR/scripts/eggbot_inbox.py" --url http://127.0.0.1:9 --state "$TMP/inbox.json" 2>&1)
rc=$?
set -e
[ "$rc" = 3 ] || fail "inbox with env exit was $rc (want 3): $out"
echo "$out" | grep -q 'fetch failed' || fail "inbox with env did not reach the fetch"
echo "[ok] network gate"

echo "SMOKE PASS"
