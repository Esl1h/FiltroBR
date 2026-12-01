"""Writes the upstream filter lists to files, so tools/engine_eval can load them.

Usage: python3 tools/crawl/fetch_lists.py [--out lists] [--cache .cache/upstream]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dedupe import UPSTREAMS
from upstream import fetch


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path("lists"))
    parser.add_argument("--cache", type=Path, default=Path(".cache/upstream"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name, url in UPSTREAMS.items():
        (args.out / f"{name}.txt").write_text(fetch(url, args.cache), encoding="utf-8")
    print(f"{len(UPSTREAMS)} lists written to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
