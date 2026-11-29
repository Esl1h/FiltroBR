#!/usr/bin/env python3
"""Reports rules in src/ that an upstream list already carries, and fails on new ones.

Rules are compared after normalizing (whitespace, cosmetic domain order, network option
order). Only exact matches count: a generic upstream rule that covers ours is not found.
Usage: tools/dedupe.py [--base REF | --new-rules FILE] [--cache DIR] [--upstream-dir DIR]
"""

import argparse
import re
import subprocess
import sys
import urllib.error
from pathlib import Path

from upstream import fetch

ADGUARD = "https://filters.adtidy.org/extension/ublock/filters"
UPSTREAMS = {
    "adguard-spanish-portuguese": f"{ADGUARD}/9.txt",
    "adguard-base": f"{ADGUARD}/2.txt",
    "adguard-tracking": f"{ADGUARD}/3.txt",
    "adguard-annoyances": f"{ADGUARD}/14.txt",
    "easylist": "https://easylist.to/easylist/easylist.txt",
    "easyprivacy": "https://easylist.to/easylist/easyprivacy.txt",
    "easylist-portuguese": "https://easylist-downloads.adblockplus.org/easylistportuguese.txt",
    "ubo-filters": "https://ublockorigin.github.io/uAssets/filters/filters.txt",
    "ubo-privacy": "https://ublockorigin.github.io/uAssets/filters/privacy.txt",
    "ubo-cookies": "https://ublockorigin.github.io/uAssets/filters/annoyances-cookies.txt",
    "ubo-annoyances": "https://ublockorigin.github.io/uAssets/filters/annoyances-others.txt",
}

COSMETIC = re.compile(r"^(?!\||@@|/)(?P<domains>[^#]*)(?P<op>#[@?$%]?#)(?P<body>.+)$")
OPTIONS = re.compile(r"^[a-z0-9_~=,.|-]+$")


def normalize(line: str) -> str | None:
    line = line.strip()
    if not line or line.startswith(("!", "[")):
        return None
    cosmetic = COSMETIC.match(line)
    if cosmetic:
        domains = ",".join(sorted(d.strip().lower() for d in cosmetic["domains"].split(",")))
        return f"{domains}{cosmetic['op']}{cosmetic['body'].strip()}"
    pattern, sep, options = line.rpartition("$")
    if sep and OPTIONS.match(options.lower()):
        return f"{pattern}${','.join(sorted(options.lower().split(',')))}"
    return line


def source_rules(src: Path):
    for path in sorted(src.rglob("*.txt")):
        if path.name == "protected-domains.txt":
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            key = normalize(line)
            if key:
                yield path, number, line.strip(), key


def added_rules(base: str, src: Path) -> set[str]:
    diff = subprocess.run(
        ["git", "diff", "-U0", base, "--", str(src)], capture_output=True, text=True, check=True
    ).stdout
    return {
        line[1:].strip() for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++")
    }


def upstream_matches(wanted: set[str], upstream_dir: Path | None, cache: Path) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for name, url in UPSTREAMS.items():
        if upstream_dir is not None:
            path = upstream_dir / f"{name}.txt"
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
        else:
            text = fetch(url, cache)
        for line in text.splitlines():
            key = normalize(line)
            if key in wanted:
                found.setdefault(key, []).append(name)
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--src", type=Path, default=Path("src"))
    parser.add_argument("--base", help="git ref; rules added since it must not be upstream")
    parser.add_argument("--new-rules", type=Path, help="file with the added rules, one per line")
    parser.add_argument("--cache", type=Path, default=Path(".cache/upstream"))
    parser.add_argument("--upstream-dir", type=Path, help="read <name>.txt lists from here, no download")
    args = parser.parse_args(argv)

    new: set[str] = set()
    if args.new_rules:
        new = {line.strip() for line in args.new_rules.read_text(encoding="utf-8").splitlines()}
    elif args.base:
        new = added_rules(args.base, args.src)

    rules = list(source_rules(args.src))
    try:
        found = upstream_matches({key for *_, key in rules}, args.upstream_dir, args.cache)
    except (urllib.error.URLError, OSError) as err:
        print(f"cannot read the upstream lists: {err}", file=sys.stderr)
        return 2

    duplicated_new = 0
    for path, number, line, key in rules:
        if key in found:
            is_new = line in new
            duplicated_new += is_new
            print(f"{path}:{number}: {'NEW ' if is_new else ''}already in {', '.join(found[key])}: {line}")

    print(
        f"{sum(key in found for *_, key in rules)} of {len(rules)} rules are already upstream; "
        f"{duplicated_new} of them are new"
    )
    return 1 if duplicated_new else 0


if __name__ == "__main__":
    sys.exit(main())
