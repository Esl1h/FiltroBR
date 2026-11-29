#!/usr/bin/env bash
# Checks the rules in src/ against docs/POLICY.md. Usage: scripts/lint.sh [base-ref]
# With a base ref, every rule added since that ref needs an evidence comment (a URL or a
# YYYY-MM-DD date) earlier in its block; legacy rules are exempt. SRC_DIR, PROTECTED_FILE and
# NEW_RULES_FILE (the added rules, one per line, instead of asking git) exist for tests.
set -euo pipefail

cd "$(dirname "$0")/.."

SRC_DIR=${SRC_DIR:-src}
PROTECTED_FILE=${PROTECTED_FILE:-$SRC_DIR/allowlist/protected-domains.txt}
base=${1:-}

new_rules=${NEW_RULES_FILE:-/dev/null}
if [ -n "$base" ]; then
  WORK=$(mktemp -d)
  trap 'rm -rf "$WORK"' EXIT
  new_rules=$WORK/new
  git diff -U0 "$base" -- "$SRC_DIR" | sed -n 's/^+\([^+].*\)$/\1/p' > "$new_rules"
fi

if [ ! -f "$PROTECTED_FILE" ]; then
  echo "missing protected domains file: $PROTECTED_FILE" >&2
  exit 1
fi

mapfile -t files < <(find "$SRC_DIR" -type f -name '*.txt' | LC_ALL=C sort)

awk -v pf="$PROTECTED_FILE" -v nf="$new_rules" '
  function under(d, p) {
    return length(d) > length(p) && substr(d, length(d) - length(p)) == "." p
  }
  function protected_by(d,   i) {
    for (i = 1; i <= np; i++) {
      if (d == prot[i] || under(d, prot[i]) || under(prot[i], d)) return prot[i]
    }
    return ""
  }
  function err(msg) {
    printf "%s:%d: %s\n", FILENAME, FNR, msg
    bad = 1
  }

  BEGIN {
    # Cosmetic properties that only restyle; unlocking scroll or height is allowed.
    aesthetic = "^(color|background(-[a-z]+)*|font(-[a-z]+)*|margin(-[a-z]+)*|padding(-[a-z]+)*|border(-[a-z]+)*|text-[a-z-]+|line-height|letter-spacing|box-shadow|outline|cursor)$"
    forbidden = "(^|[^a-z0-9_-])(#|[.])?(footer|nav|comments?|sidebar|mw-sidebar)([^a-z0-9_-]|$)"
    while ((getline line < pf) > 0) {
      sub(/[ \t\r]+$/, "", line)
      if (line != "" && line !~ /^!/) prot[++np] = tolower(line)
    }
    close(pf)
    while ((getline line < nf) > 0) newrule[line] = 1
    close(nf)
  }

  FNR == 1 {
    evidence = 0
    if ($0 !~ /^! === .+ ===$/) err("first line must be a header like: ! === site ===")
  }
  /^[ \t]/ || /[ \t\r]$/ { err("leading or trailing whitespace") }
  FILENAME == pf { next }
  NF == 0 { evidence = 0; next }
  /^!/ {
    if ($0 ~ /^! === /) evidence = 0
    else if ($0 ~ /https?:\/\// || $0 ~ /[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]/) evidence = 1
    next
  }

  {
    rule = $0
    if (rule in seen) err("duplicate of " seen[rule])
    else seen[rule] = FILENAME ":" FNR
    if ((rule in newrule) && !evidence) err("new rule without an evidence comment (URL or YYYY-MM-DD) before it: " rule)

    if (rule ~ /^(\|\||\||\/)/) {
      host = rule
      sub(/^\|\|?/, "", host)
      sub(/[\^\/$*|:?].*$/, "", host)
      if (host ~ /\./ && (p = protected_by(tolower(host))) != "") err("blocks protected domain " p ": " rule)
    } else if (rule !~ /^@@/ && match(rule, /#(@|\?|\$|%)?#/)) {
      domains = substr(rule, 1, RSTART - 1)
      sel = tolower(substr(rule, RSTART + RLENGTH))
      if (domains == "" || domains == "*") err("cosmetic rule without a domain: " rule)
      n = split(domains, ds, ",")
      for (i = 1; i <= n; i++) {
        d = tolower(ds[i])
        if (d ~ /^~/ || d ~ /\*/) continue
        if ((p = protected_by(d)) != "") err("touches protected domain " p ": " rule)
      }
      core = sel
      if (sel ~ /:style\(/) {
        decl = sel
        sub(/^.*:style\(/, "", decl)
        sub(/\)[^)]*$/, "", decl)
        m = split(decl, props, ";")
        for (j = 1; j <= m; j++) {
          prop = props[j]
          sub(/:.*$/, "", prop)
          gsub(/[ \t]/, "", prop)
          if (prop ~ aesthetic) err("aesthetic :style() property \"" prop "\": " rule)
        }
        sub(/:style\(.*$/, "", core)
      }
      if (core ~ forbidden) err("selector hides navigation, footer, sidebar or comments: " rule)
    }
  }

  END { exit bad }
' "${files[@]}"
