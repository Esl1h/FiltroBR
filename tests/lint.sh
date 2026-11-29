#!/usr/bin/env bash
# Tests scripts/lint.sh against the fixtures in tests/fixtures.
set -euo pipefail

cd "$(dirname "$0")/.."

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fail=0

# lint <src-dir> [env...]: prints the exit status, output goes to $tmp/out.
lint() {
  local status=0 dir=$1
  shift
  env SRC_DIR="$dir" "$@" scripts/lint.sh > "$tmp/out" 2>&1 || status=$?
  echo "$status"
}

expect() { # expect <message-fragment>
  grep -qF -- "$1" "$tmp/out" || { printf 'FAIL: missing "%s"\n' "$1" >&2; fail=1; }
}

if [ "$(lint tests/fixtures/lint-good)" != 0 ]; then
  echo 'FAIL: good tree rejected' >&2
  cat "$tmp/out" >&2
  fail=1
fi

if [ "$(lint tests/fixtures/lint-bad)" != 1 ]; then
  echo 'FAIL: bad tree accepted' >&2
  fail=1
fi
for fragment in \
  'bad.txt:2: leading or trailing whitespace' \
  'bad.txt:3: cosmetic rule without a domain' \
  'bad.txt:5: duplicate of tests/fixtures/lint-bad/ads/bad.txt:4' \
  'bad.txt:6: selector hides navigation, footer, sidebar or comments' \
  'bad.txt:7: selector hides navigation, footer, sidebar or comments' \
  'bad.txt:8: aesthetic :style() property "color"' \
  'bad.txt:9: aesthetic :style() property "background"' \
  'bad.txt:10: touches protected domain gov.br' \
  'bad.txt:11: blocks protected domain gov.br' \
  'noheader.txt:1: first line must be a header'; do
  expect "$fragment"
done
if grep -qF 'bad.txt:12' "$tmp/out"; then
  echo 'FAIL: an @@ exception on a protected domain was flagged' >&2
  fail=1
fi

new=tests/fixtures/lint-new-rules.txt
check_evidence=$(lint tests/fixtures/lint-good NEW_RULES_FILE="$new")
[ "$check_evidence" = 1 ] || { echo 'FAIL: new rule without evidence accepted' >&2; fail=1; }
expect 'site.txt:10: new rule without an evidence comment'
if grep -qF 'site.txt:3' "$tmp/out"; then
  echo 'FAIL: new rule with evidence was flagged' >&2
  fail=1
fi

if [ "$(lint tests/fixtures/lint-good PROTECTED_FILE=tests/fixtures/none.txt)" != 1 ]; then
  echo 'FAIL: missing protected file accepted' >&2
  fail=1
fi

[ "$fail" -eq 0 ] && echo 'OK: lint.sh'
exit "$fail"
