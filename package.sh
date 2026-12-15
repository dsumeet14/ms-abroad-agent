#!/usr/bin/env bash
# Build dist/ms-abroad-agent.skill (a zip of the skill folder) for uploading to claude.ai.
# Works with `zip` if installed, otherwise falls back to Python's zipfile (e.g. Git Bash on Windows).
set -euo pipefail
cd "$(dirname "$0")"
NAME=ms-abroad-agent
OUT="dist/$NAME.skill"
mkdir -p dist
rm -f "$OUT"
if command -v zip >/dev/null 2>&1; then
  (cd skills && zip -qr "../$OUT" "$NAME" -x "*/__pycache__/*" "*.pyc" "*.DS_Store")
else
  PY=$(command -v python3 || command -v python)
  "$PY" - "$NAME" "$OUT" <<'PY'
import os, sys, zipfile
name, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(os.path.join("skills", name)):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in files:
            if f.endswith(".pyc") or f == ".DS_Store":
                continue
            p = os.path.join(root, f)
            z.write(p, os.path.relpath(p, "skills").replace(os.sep, "/"))
PY
fi
echo "Created $OUT"
