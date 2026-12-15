#!/usr/bin/env bash
# Run every experiments/check-*.py plus the ontology and page validators, one line per result.
# Usage: bash experiments/run-all-checks.sh [repo_dir]
# Prints PASS/FAIL/SKIP per script and a final count, and exits 1 if anything failed.
# Checks listed in experiments/archived-checks.tsv run at their pinned commit in a temporary worktree.
# Tools that need external input (a downloaded archive or network access) are skipped with the reason.
set -u
ROOT="${1:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$ROOT" || exit 2
declare -A SKIP=(
  [experiments/check-crem-human-ratings.py]="audit tool: needs the publisher's supplementary archive as an argument"
  [experiments/check-manuscript-citations.py]="fetch tool: queries arXiv and needs --output"
)
declare -A PIN=()
while IFS=$'\t' read -r script commit _; do
  case "$script" in ''|'#'*) continue ;; esac
  PIN[$script]=$commit
done < experiments/archived-checks.tsv
pass=0; fail=0; skip=0; failed=()
log=$(mktemp)
run() { timeout 900 python3 "$1" >"$log" 2>&1; }
for f in experiments/validate-ontology.py experiments/validate-page.py experiments/check-*.py; do
  [ -f "$f" ] || continue
  if [ -n "${SKIP[$f]:-}" ]; then echo "SKIP $f (${SKIP[$f]})"; skip=$((skip+1)); continue; fi
  label=$f; ok=1
  if [ -n "${PIN[$f]:-}" ]; then
    label="$f @ ${PIN[$f]:0:7}"
    wt=$(mktemp -d)
    if git worktree add -q --detach "$wt" "${PIN[$f]}" 2>/dev/null; then
      (cd "$wt" && run "$f") || ok=0
      git worktree remove --force "$wt"
    else
      ok=0; rmdir "$wt" 2>/dev/null
    fi
  else
    run "$f" || ok=0
  fi
  if [ $ok = 1 ]; then echo "PASS $label"; pass=$((pass+1)); else echo "FAIL $label"; tail -n 15 "$log" | sed 's/^/    | /'; fail=$((fail+1)); failed+=("$label"); fi
done
# Builders and checks may rewrite this archived record; it must never change.
git checkout -q -- references/reviews/ontology-v2.10-implementation.json 2>/dev/null || true
rm -f "$log"
echo "passed $pass, failed $fail, skipped $skip"
for f in "${failed[@]}"; do echo "  failed: $f"; done
[ $fail = 0 ]
