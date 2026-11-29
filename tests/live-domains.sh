#!/usr/bin/env bash
# Tests scripts/live-domains.sh: a live domain passes, an NXDOMAIN one only warns.
set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v dig > /dev/null || ! dig +short +time=3 +tries=1 example.com | grep -q .; then
  echo 'SKIP: live-domains needs dig and working DNS'
  exit 0
fi

fail=0
status=0
out=$(DOMAINS_FILE=tests/fixtures/live-domains.txt scripts/live-domains.sh 2>&1) || status=$?

[ "$status" = 0 ] || { echo "FAIL: a dead domain must not fail the script (exit $status)" >&2; fail=1; }
grep -qF 'warning: NXDOMAIN: filtrobr-test-does-not-exist.invalid' <<< "$out" || { echo 'FAIL: NXDOMAIN not reported' >&2; fail=1; }
grep -qF 'warning: NXDOMAIN: example.com' <<< "$out" && { echo 'FAIL: a live domain was reported dead' >&2; fail=1; }
grep -qF '2 domains checked, 1 NXDOMAIN' <<< "$out" || { echo "FAIL: wrong summary: $out" >&2; fail=1; }

out=$(DOMAINS_FILE=tests/fixtures/live-domains.txt scripts/live-domains.sh HEAD 2>&1)
grep -qF '0 domains checked, 0 NXDOMAIN' <<< "$out" || { echo "FAIL: base mode checked unchanged domains: $out" >&2; fail=1; }

[ "$fail" -eq 0 ] && echo 'OK: live-domains'
exit "$fail"
