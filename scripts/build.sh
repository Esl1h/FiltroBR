#!/usr/bin/env bash
# Builds dist/ and filters.txt from src/. With an unchanged source every output
# stays byte-identical: Version and Last modified only move when the body does.
set -euo pipefail

cd "$(dirname "$0")/.."

NAME=filtrobr
HOME_URL=https://github.com/Esl1h/FiltroBR

# sources <path>...: *.txt files of each directory in C-locale order; plain files pass through.
sources() {
  local p
  for p in "$@"; do
    [ -e "$p" ] || continue # network/ and allowlist/exceptions.txt exist only once they hold rules
    if [ -d "$p" ]; then
      find "$p" -type f -name '*.txt' | LC_ALL=C sort
    else
      echo "$p"
    fi
  done
}

# body <file>...: one blank line after each file, exact duplicate rules dropped, no trailing blanks.
body() {
  local f
  for f in "$@"; do
    cat "$f"
    echo
  done | awk '
    /^!/ || NF == 0 || !seen[$0]++ { line[++n] = $0 }
    END {
      while (n > 0 && line[n] == "") n--
      for (i = 1; i <= n; i++) print line[i]
    }'
}

# to_adguard: uBO body on stdin, AdGuard syntax on stdout.
to_adguard() {
  node tools/adguard/convert.mjs
}

# emit <out> <title> <description> <extra-header-lines> <body-filter> <source>...
# The filter is a command that rewrites the body (cat for none); the version only
# moves when the filtered body changes.
emit() {
  local out=$1 title=$2 desc=$3 extra=$4 filter=$5
  shift 5
  local files tmp="$WORK/body" today n=1 old=
  mapfile -t files < <(sources "$@")
  body "${files[@]}" | "$filter" > "$tmp"

  if [ -f "$out" ]; then
    if awk 'f { print } /^$/ && !f { f = 1 }' "$out" | cmp -s - "$tmp"; then
      return
    fi
    old=$(sed -n 's/^! Version: //p' "$out")
  fi

  today=$(date -u +%Y.%m.%d)
  case $old in
    "$today".*) n=$(( ${old##*.} + 1 )) ;;
  esac

  {
    echo '[Adblock Plus 2.0]'
    echo "! Title: $title"
    echo "! Description: $desc"
    echo "! Homepage: $HOME_URL"
    echo "! Support: $HOME_URL/issues"
    echo "! License: $HOME_URL/blob/main/LICENSE"
    echo "! Version: $today.$n"
    echo "! Last modified: $(date -u -R)"
    echo '! Expires: 1 day'
    echo "! Entries: $(awk '!/^!/ && NF { c++ } END { print c + 0 }' "$tmp")"
    if [ -n "$extra" ]; then
      printf '%s\n' "$extra"
    fi
    echo
    cat "$tmp"
  } > "$out"
}

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

if [ ! -d tools/adguard/node_modules ]; then
  echo 'missing AdGuard converter: run npm ci --prefix tools/adguard' >&2
  exit 1
fi

mkdir -p dist

emit "dist/$NAME.txt" "FiltroBR" \
  "Anúncios e incômodos em sites usados por brasileiros. Complementa a AdGuard Espanhol/Português, a EasyList e o uBlock filters." \
  "" cat src/network src/ads src/annoyances src/allowlist/exceptions.txt

emit "dist/$NAME-ads.txt" "FiltroBR: anúncios" \
  "Somente anúncios em sites usados por brasileiros." \
  "" cat src/network src/ads

emit "dist/$NAME-annoyances.txt" "FiltroBR: incômodos" \
  "Somente incômodos (newsletter, pedidos de assinatura, banners de WhatsApp e Google News) em sites usados por brasileiros." \
  "" cat src/annoyances

emit "dist/$NAME-adguard.txt" "FiltroBR: AdGuard" \
  "A lista principal convertida para a sintaxe do AdGuard (scriptlets e :style())." \
  "" to_adguard src/network src/ads src/annoyances src/allowlist/exceptions.txt

emit "dist/$NAME-paywall.txt" "FiltroBR: anti-paywall" \
  "Anti-paywall opcional, para uso pessoal, em sites brasileiros. Fica fora da lista principal de propósito." \
  "! Credits: ported from the Burlesco userscript, https://github.com/burlesco/userscript
! Not reachable by any filter: jota.info, ft.com, wsj.com, haaretz.com, haaretz.co.il and
! gauchazh.clicrbs.com.br depend on User-Agent/Referer spoofing. Use the Burlesco userscript
! in Tampermonkey for those." \
  cat src/paywall

scripts/domains.sh

# filters.txt is kept only so existing subscribers do not break.
if ! cmp -s "dist/$NAME.txt" filters.txt; then
  cp "dist/$NAME.txt" filters.txt
fi
