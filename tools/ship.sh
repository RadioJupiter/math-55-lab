#!/usr/bin/env bash
# Build, verify (links + KaTeX render in headless Chrome), then commit and push.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 build.py
timeout 900 python3 -u tools/check_site.py > /tmp/m55chk.log 2>&1 || { tail -20 /tmp/m55chk.log; exit 1; }
tail -3 /tmp/m55chk.log
[ "$(gh repo view RadioJupiter/math-55-lab --json visibility -q .visibility)" = "PRIVATE" ] || { echo "repo not private, aborting"; exit 1; }
git add -A
git commit -qm "$1"
git push -q origin main
git log -1 --format=%H
