#!/usr/bin/env bash
# Run every experiments/check-*.py plus the ontology and page validators, one line per result.
# Usage: bash experiments/run-all-checks.sh [repo_dir]
# Prints PASS/FAIL per script and a final count. Does not stop on the first failure.
set -u
ROOT="${1:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$ROOT" || exit 2
pass=0; fail=0; failed=()
for f in experiments/validate-ontology.py experiments/validate-page.py experiments/check-*.py; do
  [ -f "$f" ] || continue
  if timeout 900 python3 "$f" >/dev/null 2>&1; then
    echo "PASS $f"; pass=$((pass+1))
  else
    echo "FAIL $f"; fail=$((fail+1)); failed+=("$f")
  fi
done
# Builders and checks may rewrite this archived record; it must never change.
git checkout -q -- references/reviews/ontology-v2.10-implementation.json 2>/dev/null || true
echo "passed $pass, failed $fail"
for f in "${failed[@]}"; do echo "  failed: $f"; done
