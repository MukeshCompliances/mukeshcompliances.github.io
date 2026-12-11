#!/usr/bin/env bash
# Needs no private data. Any GSTIN, PAN or e-mail in tracked files or commit messages that is not in
# _dev/allowed_ids.txt (made-up / official sample values only) stops the push. Exit 0 = clean.
cd "$(dirname "$0")/.."
RE='\b[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b|\b[A-Z]{3}[PCHFATBLJG][A-Z][0-9]{4}[A-Z]\b|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}'
NEW=$( { git grep -h -o -E "$RE" -- . ':(exclude)_dev/allowed_ids.txt' || [ $? -eq 1 ] || echo SCAN_ERROR; git log --all --format=%B | grep -o -E "$RE"; } | sort -u | grep -v -x -F -f _dev/allowed_ids.txt )
if [ -n "$NEW" ]; then echo "INCOMPLETE: GSTIN / PAN / e-mail not in _dev/allowed_ids.txt (real client data?):"; echo "$NEW" | sed -E 's/^(.{3}).*(.{2})$/  \1…\2/'; exit 1; fi
echo "id scan OK"
