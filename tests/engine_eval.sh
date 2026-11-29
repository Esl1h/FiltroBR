#!/usr/bin/env bash
# Tests tools/engine_eval: blocking, exceptions, cosmetic selectors and malformed input.
set -euo pipefail

cd "$(dirname "$0")/.."

manifest=tools/engine_eval/Cargo.toml
cargo build --locked --release --quiet --manifest-path "$manifest"
bin=tools/engine_eval/target/release/engine_eval

tab=$'\t'
sep=$'\x1f'
questions=$(printf '%s\n' \
  "N${tab}https://ads.example/x.js${tab}https://example.com/${tab}script" \
  "N${tab}https://ads.example/ok/y.js${tab}https://example.com/${tab}script" \
  "N${tab}https://other.example/a.js${tab}https://example.com/${tab}script" \
  "C${tab}https://example.com/${tab}${tab}" \
  "C${tab}https://example.com/${tab}generic-ad foo${tab}" \
  "C${tab}https://elsewhere.example/${tab}${tab}" \
  "X${tab}oops" \
  "N${tab}data:text/plain,x${tab}https://example.com/${tab}image")
expected=$(printf '%s\n' \
  1 \
  0 \
  0 \
  .banner \
  ".banner${sep}.generic-ad" \
  '' \
  "E${tab}bad request: X${tab}oops" \
  "E${tab}hostname parsing failed: data:text/plain,x")

actual=$(printf '%s\n' "$questions" | "$bin" tests/fixtures/engine-list.txt)
if [ "$actual" != "$expected" ]; then
  echo 'FAIL: engine_eval answers differ' >&2
  diff <(printf '%s\n' "$expected" | cat -A) <(printf '%s\n' "$actual" | cat -A) >&2 || true
  exit 1
fi

status=0
"$bin" tests/fixtures/missing.txt < /dev/null 2> /dev/null || status=$?
if [ "$status" -ne 2 ]; then
  echo "FAIL: a missing list must exit 2, got $status" >&2
  exit 1
fi
status=0
"$bin" < /dev/null 2> /dev/null || status=$?
if [ "$status" -ne 2 ]; then
  echo "FAIL: no arguments must exit 2, got $status" >&2
  exit 1
fi

echo 'OK: engine_eval'
