#!/usr/bin/env bash
# Builds the DNS formats in dist/domains/ from the plain ||domain^ rules in
# src/network. A protected domain never comes out, nor any parent that would
# cover one. NETWORK_DIR, PROTECTED_FILE and OUT_DIR exist so tests can point
# the script at fixtures. Output has no timestamps, so a rerun never diffs.
set -euo pipefail

cd "$(dirname "$0")/.."

NETWORK_DIR=${NETWORK_DIR:-src/network}
PROTECTED_FILE=${PROTECTED_FILE:-src/allowlist/protected-domains.txt}
OUT_DIR=${OUT_DIR:-dist/domains}
HOME_URL=https://github.com/Esl1h/FiltroBR

# A path, wildcard or modifier restricts a rule to some page contexts, which DNS
# cannot express, so only a bare ||domain^ qualifies.
plain_rules() {
  awk '
    /^[[:space:]]*(!|$)/ { next }
    /^\|\|[^|^$*\/ ]+\^$/ { print substr($0, 3, length($0) - 3); next }
    { print "skipped (not a plain ||domain^): " $0 > "/dev/stderr" }
  ' "$@"
}

# Lowercase, drop a trailing dot and punycode (IDNA 2003) one domain per line.
# shortcut: a malformed label ends in a Python traceback, wrap it if users hit it.
normalize() {
  python3 -c '
import sys
for line in sys.stdin:
    print(line.strip().lower().rstrip(".").encode("idna").decode("ascii"))'
}

# Fails the build on any invalid domain instead of dropping it silently.
validate() {
  awk '
    function ok(d,   n, i, p) {
      if (length(d) > 253) return 0
      n = split(d, p, ".")
      if (n < 2) return 0
      for (i = 1; i <= n; i++) {
        if (length(p[i]) > 63 || p[i] !~ /^[a-z0-9]([a-z0-9-]*[a-z0-9])?$/) return 0
      }
      return p[n] ~ /^[a-z]/
    }
    ok($0) { print; next }
    { print "invalid domain: " $0 > "/dev/stderr"; bad = 1 }
    END { exit bad }
  '
}

drop_protected() {
  awk -v pf="$PROTECTED_FILE" '
    function under(d, p) {
      return length(d) > length(p) && substr(d, length(d) - length(p)) == "." p
    }
    BEGIN {
      while ((getline line < pf) > 0) {
        sub(/[[:space:]]+$/, "", line)
        if (line != "" && line !~ /^!/) prot[++np] = tolower(line)
      }
      close(pf)
    }
    {
      for (i = 1; i <= np; i++) {
        if ($0 == prot[i] || under($0, prot[i]) || under(prot[i], $0)) {
          print "protected, dropped: " $0 " (" prot[i] ")" > "/dev/stderr"
          next
        }
      }
      print
    }
  '
}

# header <comment-prefix> <format>
header() {
  printf '%s Title: FiltroBR: domínios (%s)\n' "$1" "$2"
  printf '%s Description: Domínios bloqueados pela FiltroBR, derivados de src/network. Domínios protegidos nunca entram.\n' "$1"
  printf '%s Homepage: %s\n' "$1" "$HOME_URL"
  printf '%s License: %s/blob/main/LICENSE\n' "$1" "$HOME_URL"
  printf '%s Entries: %s\n\n' "$1" "$count"
}

# each <before> <after>: one line per domain.
each() {
  awk -v pre="$1" -v post="$2" '{ print pre $0 post }' <<< "$domains"
}

# Without the protected list the filter would pass everything, so refuse to run.
if [ ! -f "$PROTECTED_FILE" ]; then
  echo "missing protected domains file: $PROTECTED_FILE" >&2
  exit 1
fi

domains=
if [ -d "$NETWORK_DIR" ]; then
  mapfile -t files < <(find "$NETWORK_DIR" -type f -name '*.txt' | LC_ALL=C sort)
  if [ "${#files[@]}" -gt 0 ]; then
    domains=$(plain_rules "${files[@]}" | normalize | validate | drop_protected | LC_ALL=C sort -u)
  fi
fi

if [ -z "$domains" ]; then
  echo "no domains in $NETWORK_DIR, nothing generated" >&2
  rm -rf "${OUT_DIR:?}"
  exit 0
fi

count=$(wc -l <<< "$domains")
mkdir -p "$OUT_DIR"

{ header '!' adblock; each '||' '^'; } > "$OUT_DIR/adblock.txt"
{ header '#' domains; each '' ''; } > "$OUT_DIR/domains.txt"
{ header '#' wildcard; each '*.' ''; } > "$OUT_DIR/wildcard.txt"
{ header '#' hosts; each '0.0.0.0 ' ''; } > "$OUT_DIR/hosts.txt"
{ header '#' dnsmasq; each 'local=/' '/'; } > "$OUT_DIR/dnsmasq.conf"
{ header '#' unbound; each 'local-zone: "' '." always_nxdomain'; } > "$OUT_DIR/unbound.conf"

# The RPZ serial must grow whenever the rules change: use the commit time of the
# last change to the sources, and 1 when there is no git history to ask.
serial=$(git log -1 --format=%ct -- "$NETWORK_DIR" 2>/dev/null) || serial=
{
  header ';' rpz
  printf '%s\n' "\$TTL 300"
  echo "@ IN SOA localhost. root.localhost. ${serial:-1} 3600 900 2592000 7200"
  echo '  IN NS localhost.'
  awk '{ print $0 " CNAME ."; print "*." $0 " CNAME ." }' <<< "$domains"
} > "$OUT_DIR/rpz.txt"
