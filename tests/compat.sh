#!/usr/bin/env bash
# Tests scripts/compat.sh: the committed doc matches its source, and malformed sources are rejected.
set -euo pipefail

cd "$(dirname "$0")/.."

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fail=0

if ! scripts/compat.sh "$tmp/out.md" || ! diff -u docs/COMPATIBILITY.md "$tmp/out.md"; then
  echo 'FAIL: docs/COMPATIBILITY.md is out of date: run scripts/compat.sh and commit the result' >&2
  fail=1
fi

# reject <name> <expected-message> <yaml>: the generator must fail and leave the output alone.
reject() {
  local status=0
  printf '%s\n' "$3" > "$tmp/in.yml"
  echo keep > "$tmp/keep.md"
  COMPAT_FILE="$tmp/in.yml" scripts/compat.sh "$tmp/keep.md" 2> "$tmp/err" || status=$?
  if [ "$status" -eq 0 ]; then
    echo "FAIL: $1 accepted" >&2
    fail=1
  elif ! grep -qF -- "$2" "$tmp/err"; then
    echo "FAIL: $1: missing message \"$2\"" >&2
    fail=1
  elif [ "$(cat "$tmp/keep.md")" != keep ]; then
    echo "FAIL: $1: output was overwritten" >&2
    fail=1
  fi
}

good='- client: X
  lists: a.txt
  status: untested
  checked: c
  not_checked: n'

reject 'unknown status' 'status must be tested or untested' "${good/untested/maybe}"
reject 'missing field' 'needs lists, checked and not_checked' "${good/  checked: c/}"
reject 'stray line' 'unexpected line: oops' "$good
oops"
reject 'no entries' 'no entries' '# only a comment'

echo "$good" > "$tmp/in.yml"
COMPAT_FILE="$tmp/in.yml" scripts/compat.sh "$tmp/ok.md"
grep -qxF -- '- Estado: não testado em cliente real' "$tmp/ok.md" || { echo 'FAIL: good source not rendered' >&2; fail=1; }

[ "$fail" -eq 0 ] && echo 'OK: compat.sh'
exit "$fail"
