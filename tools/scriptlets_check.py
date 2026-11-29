#!/usr/bin/env python3
"""Checks that every +js() scriptlet in src/ exists in uBlock Origin and is not a trusted one.

The names come from the headings of uBO's Resources Library wiki page, which lists each
scriptlet and each alias. Struck-through headings are deprecated: reported, not failed.
Usage: tools/scriptlets_check.py [--wiki-file FILE] [--cache DIR]
"""

import argparse
import re
import sys
import urllib.error
from pathlib import Path

from upstream import fetch

WIKI = "https://raw.githubusercontent.com/wiki/gorhill/uBlock/Resources-Library.md"
SCRIPTLET = re.compile(r"#@?#\+js\(\s*([^,)\s]+)")


def registry(wiki: str) -> tuple[set[str], set[str]]:
    """Returns (names, deprecated names), without the .js suffix."""
    names: set[str] = set()
    deprecated: set[str] = set()
    for line in wiki.splitlines():
        if not line.startswith("### "):
            continue
        token = line[4:].split()[0].strip("/")
        name = token.strip("~").removesuffix(".js")
        if re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            names.add(name)
            if token.startswith("~"):
                deprecated.add(name)
    return names, deprecated


def check(src: Path, names: set[str], deprecated: set[str]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for path in sorted(src.rglob("*.txt")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            match = SCRIPTLET.search(line)
            if not match:
                continue
            name = match[1].removesuffix(".js")
            where = f"{path}:{number}"
            if name.startswith("trusted-"):
                errors.append(f"{where}: trusted scriptlet '{name}' only runs in the browser's own lists")
            elif name not in names:
                errors.append(f"{where}: unknown scriptlet '{name}'")
            elif name in deprecated:
                warnings.append(f"{where}: scriptlet '{name}' is deprecated in uBO")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--src", type=Path, default=Path("src"))
    parser.add_argument("--wiki-file", type=Path, help="read the wiki page from here, no download")
    parser.add_argument("--cache", type=Path, default=Path(".cache/upstream"))
    args = parser.parse_args(argv)

    try:
        wiki = args.wiki_file.read_text(encoding="utf-8") if args.wiki_file else fetch(WIKI, args.cache)
    except (urllib.error.URLError, OSError) as err:
        print(f"cannot read the uBO wiki: {err}", file=sys.stderr)
        return 2

    names, deprecated = registry(wiki)
    if len(names) < 50:
        print(
            f"only {len(names)} scriptlets parsed from the wiki; its format may have changed", file=sys.stderr
        )
        return 2

    errors, warnings = check(args.src, names, deprecated)
    for message in warnings:
        print(f"warning: {message}")
    for message in errors:
        print(f"error: {message}")
    print(f"{len(names)} known scriptlets, {len(warnings)} deprecated in use, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
