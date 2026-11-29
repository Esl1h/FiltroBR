#!/usr/bin/env bash
# Tests tools/compile_check against fixtures: valid rules pass, invalid ones fail with a reason.
set -euo pipefail

cd "$(dirname "$0")/.."

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fail=0

check() { cargo run --locked --release --quiet --manifest-path tools/compile_check/Cargo.toml -- "$@"; }

if ! check tests/fixtures/compile-ok.txt > "$tmp/ok" 2>&1; then
  echo 'FAIL: valid rules rejected' >&2
  cat "$tmp/ok" >&2
  fail=1
fi
grep -qF 'compile-ok.txt: 5 accepted, 0 rejected' "$tmp/ok" || { echo 'FAIL: wrong count for valid list' >&2; fail=1; }

status=0
check tests/fixtures/compile-bad.txt > "$tmp/bad" 2>&1 || status=$?
[ "$status" = 1 ] || { echo "FAIL: invalid rules gave exit $status, want 1" >&2; fail=1; }
for fragment in \
  'compile-bad.txt:3: network filter error: unrecognised option' \
  'compile-bad.txt:4: cosmetic filter error: invalid css selector' \
  'compile-bad.txt:5: cosmetic filter error: invalid action specifier' \
  'compile-bad.txt:6: cosmetic filter error' \
  'compile-bad.txt: 1 accepted, 4 rejected'; do
  grep -qF -- "$fragment" "$tmp/bad" || { echo "FAIL: missing \"$fragment\"" >&2; fail=1; }
done

status=0
check "$tmp/missing.txt" > /dev/null 2>&1 || status=$?
[ "$status" = 2 ] || { echo "FAIL: missing file gave exit $status, want 2" >&2; fail=1; }

[ "$fail" -eq 0 ] && echo 'OK: compile_check'
exit "$fail"
