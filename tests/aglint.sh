#!/usr/bin/env bash
# Tests that AGLint, with the repo config, accepts src/ and rejects a file with bad rules.
set -euo pipefail

cd "$(dirname "$0")/.."

aglint() { npm exec --prefix tools/adguard aglint -- "$@" 2>&1 | sed 's/\x1b\[[0-9;]*m//g'; }

fail=0
if ! out=$(aglint src/ads/*.txt src/annoyances/*.txt src/paywall/*.txt); then
  echo 'FAIL: AGLint rejects src/' >&2
  echo "$out" >&2
  fail=1
fi

if out=$(aglint tests/fixtures/aglint-bad.txt); then
  echo 'FAIL: AGLint accepts a file with bad rules' >&2
  fail=1
elif ! grep -q 'no-invalid-css-syntax' <<< "$out"; then
  echo 'FAIL: AGLint did not report the invalid selector' >&2
  echo "$out" >&2
  fail=1
fi

[ "$fail" -eq 0 ] && echo 'OK: aglint'
exit "$fail"
