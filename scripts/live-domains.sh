#!/usr/bin/env bash
# Resolves the blocked domains and warns about the ones that no longer exist (NXDOMAIN).
# Usage: scripts/live-domains.sh [base-ref]. With a base ref only the domains added to
# src/network since it are checked (pull requests); without one, all of them (weekly run).
# DOMAINS_FILE exists so tests can point the script at a fixture. A dead domain is a
# warning, never a failure: it only means the rule is a candidate for removal.
set -euo pipefail

cd "$(dirname "$0")/.."

DOMAINS_FILE=${DOMAINS_FILE:-dist/domains/domains.txt}
base=${1:-}

if [ ! -f "$DOMAINS_FILE" ]; then
  echo "no $DOMAINS_FILE, nothing to check" >&2
  exit 0
fi

domains=$(grep -vE '^(#|$)' "$DOMAINS_FILE" || true) # a file with no domains is fine
if [ -n "$base" ]; then
  # shortcut: compares the ASCII form only, so a new IDN rule is skipped until the weekly run.
  added=$(git diff -U0 "$base" -- src/network | sed -n 's/^+||\([^/^$*|]*\)\^$/\1/p' | tr '[:upper:]' '[:lower:]')
  domains=$(grep -Fx -f <(printf '%s\n' "$added") <<< "$domains" || true) # none added is fine
fi

checked=0
dead=0
# shortcut: sequential, switch to xargs -P once src/network holds thousands of domains.
while IFS= read -r domain; do
  [ -n "$domain" ] || continue
  checked=$((checked + 1))
  status=$(dig +noall +comments +time=3 +tries=2 A "$domain" | sed -n 's/.*status: \([A-Z]*\).*/\1/p' | head -1)
  case $status in
    NOERROR) ;;
    NXDOMAIN)
      echo "warning: NXDOMAIN: $domain"
      dead=$((dead + 1))
      ;;
    *) echo "warning: could not resolve (${status:-no answer}): $domain" ;;
  esac
done <<< "$domains"

echo "$checked domains checked, $dead NXDOMAIN"
