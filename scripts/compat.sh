#!/usr/bin/env bash
# Writes docs/COMPATIBILITY.md from tools/compat.yml. Usage: scripts/compat.sh [out]
# COMPAT_FILE overrides the source (for tests). A malformed entry fails and leaves out untouched.
set -euo pipefail

cd "$(dirname "$0")/.."

src=${COMPAT_FILE:-tools/compat.yml}
out=${1:-docs/COMPATIBILITY.md}
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

awk '
  function fail(msg) {
    printf "%s:%d: %s\n", FILENAME, FNR, msg > "/dev/stderr"
    bad = 1
  }
  function flush(   label) {
    if (!started) return
    if (lists == "" || checked == "" || not_checked == "") fail("entry \"" client "\" needs lists, checked and not_checked")
    if (status == "tested") label = "testado em cliente real"
    else if (status == "untested") label = "não testado em cliente real"
    else fail("entry \"" client "\": status must be tested or untested")
    if (n++) print ""
    print "## " client
    print ""
    print "- Listas: " lists
    print "- Estado: " label
    print "- Verificado: " checked
    print "- Não verificado: " not_checked
  }
  BEGIN {
    print "# Compatibilidade"
    print ""
    print "Gerado por `scripts/compat.sh` a partir de `tools/compat.yml`; não edite à mão. Cada cliente diz o que foi executado e o que não foi. \"Não testado em cliente real\" significa que ninguém carregou a lista no cliente e conferiu o efeito."
    print ""
  }
  /^#/ || NF == 0 { next }
  /^- client: / {
    flush()
    started = 1
    client = substr($0, 11)
    lists = checked = not_checked = status = ""
    next
  }
  /^  (lists|status|checked|not_checked): / && started {
    key = $1
    sub(/:$/, "", key)
    val = $0
    sub(/^  [a-z_]+: /, "", val)
    if (key == "lists") lists = val
    else if (key == "status") status = val
    else if (key == "checked") checked = val
    else not_checked = val
    next
  }
  { fail("unexpected line: " $0) }
  END {
    flush()
    if (!n) fail("no entries")
    exit bad
  }
' "$src" > "$tmp"

cat "$tmp" > "$out"
