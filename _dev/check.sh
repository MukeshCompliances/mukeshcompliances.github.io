#!/usr/bin/env bash
# One gate for every change. Exit code 0 = COMPLETE, anything else = INCOMPLETE.
# Needs (outside the repo, never committed):
#   BOOK_A, BOOK_B   two real state data files (json) for the real-data tests
#   LEAK_PATTERNS    a text file, one client identifier per line (GSTINs, names, invoice / IRN / e-way numbers)
set -u
cd "$(dirname "$0")/.."
fail(){ echo "INCOMPLETE: $1"; exit 1; }
[ -n "${BOOK_A:-}" ] && [ -f "$BOOK_A" ] || fail "BOOK_A data file not set"
[ -n "${BOOK_B:-}" ] && [ -f "$BOOK_B" ] || fail "BOOK_B data file not set"
[ -n "${LEAK_PATTERNS:-}" ] && [ -f "$LEAK_PATTERNS" ] || fail "LEAK_PATTERNS file not set"
# 1. syntax of the app's main script
python3 - <<'PY' || exit 1
import re,subprocess,sys
s=open('_dev/index.html',encoding='utf8').read()
open('/tmp/_chk.js','w').write(max(re.findall(r'<script>([\s\S]*?)</script>',s),key=len))
r=subprocess.run(['node','--check','/tmp/_chk.js'],capture_output=True,text=True)
if r.returncode: print("INCOMPLETE: syntax error\n"+r.stderr[:2000]); sys.exit(1)
print("syntax OK")
PY
# 2. build must succeed and the built site must be the latest source
( cd _dev/site && python3 build.py >/dev/null ) || fail "build failed"
cmp -s _dev/site/out/index.html index.html || fail "built site (index.html) is not the latest build — copy _dev/site/out/index.html to /index.html"
# 3. full test suite, no failures allowed
OUT=$(APP="$PWD/_dev/index.html" node _dev/tests_rules.js 2>&1); echo "$OUT" | tail -3
echo "$OUT" | grep -q " 0 failed" || fail "tests failed"
# 4. no client data in tracked files or in history
git grep -i -l -F -f "$LEAK_PATTERNS" -- . && fail "client data found in files above"
git log --all -p | grep -i -q -F -f "$LEAK_PATTERNS" && fail "client data found in git history"
git log --all --format=%B | grep -q -i "Co-Authored-By\|Claude-Session" && fail "attribution lines in commit messages"
echo "COMPLETE: syntax, build, tests, leak guard all passed"
