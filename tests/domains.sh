#!/usr/bin/env bash
# Tests scripts/domains.sh against the fixtures in tests/fixtures.
set -euo pipefail

cd "$(dirname "$0")/.."

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fail=0

check() { # check <name> <expected> <actual>
  if [ "$2" != "$3" ]; then
    printf 'FAIL: %s\n  expected: %s\n  actual:   %s\n' "$1" "$2" "$3" >&2
    fail=1
  fi
}

# run <network-dir> <out-dir>: prints the exit status, stderr goes to $tmp/err.
run() {
  local status=0
  NETWORK_DIR=$1 PROTECTED_FILE=${PROTECTED:-tests/fixtures/protected.txt} OUT_DIR=$2 \
    scripts/domains.sh 2> "$tmp/err" || status=$?
  echo "$status"
}

body() { sed '1,/^$/d' "$1"; }

out=$tmp/out
check 'exit status' 0 "$(run tests/fixtures/network "$out")"

check 'domains.txt' $'ads.example.com\ntracker.example.net\nxn--bcher-kva.example' "$(body "$out/domains.txt")"
check 'adblock.txt' $'||ads.example.com^\n||tracker.example.net^\n||xn--bcher-kva.example^' "$(body "$out/adblock.txt")"
check 'wildcard.txt' $'*.ads.example.com\n*.tracker.example.net\n*.xn--bcher-kva.example' "$(body "$out/wildcard.txt")"
check 'hosts.txt' $'0.0.0.0 ads.example.com\n0.0.0.0 tracker.example.net\n0.0.0.0 xn--bcher-kva.example' "$(body "$out/hosts.txt")"
check 'dnsmasq.conf' $'local=/ads.example.com/\nlocal=/tracker.example.net/\nlocal=/xn--bcher-kva.example/' "$(body "$out/dnsmasq.conf")"
check 'unbound.conf' $'local-zone: "ads.example.com." always_nxdomain\nlocal-zone: "tracker.example.net." always_nxdomain\nlocal-zone: "xn--bcher-kva.example." always_nxdomain' "$(body "$out/unbound.conf")"
check 'rpz entries' $'ads.example.com CNAME .\n*.ads.example.com CNAME .' "$(grep -F 'ads.example.com' "$out/rpz.txt")"
check 'entries header' '# Entries: 3' "$(grep Entries "$out/domains.txt")"

for dropped in evil.gov.br bb.com.br login.bb.com.br corp.example; do
  grep -qF "protected, dropped: $dropped " "$tmp/err" || { echo "FAIL: $dropped not reported as protected" >&2; fail=1; }
done
grep -qF 'skipped (not a plain ||domain^): ||path.example.org/banner^' "$tmp/err" || { echo 'FAIL: path rule not reported as skipped' >&2; fail=1; }

run tests/fixtures/network "$tmp/out2" > /dev/null
diff -r "$out" "$tmp/out2" > /dev/null || { echo 'FAIL: second run differs' >&2; fail=1; }

check 'invalid domain status' 1 "$(run tests/fixtures/network-invalid "$tmp/out3")"
grep -qF 'invalid domain: not_valid!.example' "$tmp/err" || { echo 'FAIL: invalid domain not reported' >&2; fail=1; }
[ ! -e "$tmp/out3" ] || { echo 'FAIL: output written despite invalid domain' >&2; fail=1; }

mkdir "$tmp/stale" && touch "$tmp/stale/domains.txt"
check 'empty status' 0 "$(run tests/fixtures/missing "$tmp/stale")"
[ ! -e "$tmp/stale" ] || { echo 'FAIL: stale output kept when there are no domains' >&2; fail=1; }

check 'missing protected file status' 1 "$(PROTECTED=tests/fixtures/none.txt run tests/fixtures/network "$tmp/out4")"

# Real parsers, when present.
if command -v named-checkzone > /dev/null; then
  named-checkzone rpz.filtrobr "$out/rpz.txt" > /dev/null || { echo 'FAIL: named-checkzone rejects rpz.txt' >&2; fail=1; }
else
  echo 'SKIP: named-checkzone not installed'
fi
if command -v dnsmasq > /dev/null; then
  dnsmasq --test --conf-file="$out/dnsmasq.conf" > /dev/null 2>&1 || { echo 'FAIL: dnsmasq rejects dnsmasq.conf' >&2; fail=1; }
else
  echo 'SKIP: dnsmasq not installed'
fi

[ "$fail" -eq 0 ] && echo 'OK: domains.sh'
exit "$fail"
