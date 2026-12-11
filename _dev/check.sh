#!/usr/bin/env bash
# One gate for every change. Exit code 0 = COMPLETE, anything else = INCOMPLETE.
# Needs (outside the repo, never committed):
#   BOOK_A, BOOK_B   two real state data files (json) for the real-data tests
#   LEAK_PATTERNS    a text file, one client identifier per line (GSTINs, names, invoice / IRN / e-way numbers)
set -u
cd "$(dirname "$0")/.."
fail(){ echo "INCOMPLETE: $1"; exit 1; }
[ -n "${BOOK_A:-}" ] && [ -f "$BOOK_A" ] || fail "BOOK_A data file not set (the owner's Data file of one state, .json or .json.gz)"
[ -n "${BOOK_B:-}" ] && [ -f "$BOOK_B" ] || fail "BOOK_B data file not set (the other state's Data file)"
# Data files straight from the app ("Data file" button) are .json.gz — unpack to a private temp folder
TMPD=$(mktemp -d); trap 'rm -rf "$TMPD"' EXIT
for v in BOOK_A BOOK_B; do f="${!v}"; case "$f" in *.gz) gunzip -c "$f" > "$TMPD/$v.json" || fail "cannot unpack $v"; export $v="$TMPD/$v.json";; esac; done
# Leak patterns: given privately, or built from the data files themselves (GSTINs, PANs, names, IRN / ack / e-way numbers)
if [ -z "${LEAK_PATTERNS:-}" ]; then LEAK_PATTERNS="$TMPD/leak.txt"; python3 - "$BOOK_A" "$BOOK_B" > "$LEAK_PATTERNS" <<'PY' || fail "cannot build leak patterns"
import json,sys
gen={'sundry creditors','sundry debtors','charges','port charges','bank charges','debtors for sample'}
P=set()
for f in sys.argv[1:]:
  d=json.load(open(f))
  for b in d.get('books',{}).values():
    for k in ('name','gstin'):
      if b.get(k): P.add(b[k])
    if b.get('gstin'): P.add(b['gstin'][2:12])
    for l in b.get('L',{}).values():
      g=l.get('gstin') or ''
      if len(g)==15: P.add(g); P.add(g[2:12])
      n=(l.get('n') or '').strip()
      if l.get('g') in ('sdr','scr') and len(n)>=10: P.add(n)
    for i in b.get('I',{}).values():
      n=(i.get('n') or '').strip()
      if len(n)>=10: P.add(n)
  for x in d.get('vm',{}).values():
    for v in (x.get('v') or {}).values():
      X=((v.get('gst') or {}).get('x') or {})
      for k in ('ewb','irn','ack'):
        if X.get(k): P.add(str(X[k]))
P={" ".join(str(p).split()) for p in P}  # names can hold line breaks; one pattern per name
print("\n".join(sorted(p for p in P if len(p)>=6 and p.lower() not in gen)))
PY
fi
[ -s "$LEAK_PATTERNS" ] || fail "leak pattern list is empty"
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
OUT=$(APP="$PWD/_dev/index.html" node _dev/tests_rules.js 2>&1); echo "$OUT" | grep -v "^✔" | tail -12
echo "$OUT" | grep -q " 0 failed" || fail "tests failed"
# 4. no client data in tracked files or in history
git config core.hooksPath _dev/hooks   # the same id scan runs before every push, even without this gate
./_dev/idscan.sh || exit 1
git grep -i -l -F -f "$LEAK_PATTERNS" -- . && fail "client data found in files above"
git log --all -p | grep -i -q -F -f "$LEAK_PATTERNS" && fail "client data found in git history"
git log --all --format=%B | grep -q -i "Co-Authored-By\|Claude-Session" && fail "attribution lines in commit messages"
echo "COMPLETE: syntax, build, tests, leak guard all passed"
