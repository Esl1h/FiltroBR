#!/usr/bin/env bash
# Phase 2 acceptance: no browser-local scriptlet is published, and every rule in
# tests/sites.yml is really in the paywall list.
set -euo pipefail

cd "$(dirname "$0")/.."

fail=0

if grep -nE '\+js\((user-|trusted-)' dist/*.txt filters.txt; then
  echo 'FAIL: user-* or trusted-* scriptlet in a published list' >&2
  fail=1
fi

rules=$(sed -n "s/^    - '\(.*\)'\$/\1/p" tests/sites.yml)
if [ -z "$rules" ]; then
  echo 'FAIL: no rules found in tests/sites.yml' >&2
  fail=1
fi

while IFS= read -r rule; do
  if ! grep -qxF -- "$rule" dist/filtrobr-paywall.txt; then
    echo "FAIL: missing from filtrobr-paywall.txt: $rule" >&2
    fail=1
  fi
done <<< "$rules"

[ "$fail" -eq 0 ] && echo "OK: $(wc -l <<< "$rules") rules checked"
exit "$fail"
