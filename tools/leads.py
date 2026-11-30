#!/usr/bin/env python3
"""Turns third-party filter lists into leads: hosts worth investigating, never rules to copy.

Only host names leave a list; rule text is dropped on purpose, because most of these lists
carry no license that lets us reuse it (see docs/LEADS.md). Each host ends with one status:
protected (never blocked), gone (NXDOMAIN on every retry), covered (the reference lists
already block it) or lead. A host seen in `||host` rules is "blocked"; one only seen as the
site of a cosmetic or domain= rule is "site".
Usage: tools/leads.py LIST... [--ref LIST ...] [--out FILE]
"""

import argparse
import re
import socket
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "crawl"))

from coverage import Reference

HOST = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")
NETWORK = re.compile(r"^\|\|([^^/:$|*]+)")
COSMETIC = re.compile(r"^([^#]+)#[?$%]?#")
SITES = re.compile(r"[$,]domain=([^,]+)")
THIRD_PARTY_SOURCE = "https://example.com.br/"


def hosts_in(text: str) -> dict[str, set[str]]:
    """Host -> {"blocked", "site"}. Exceptions, generic rules, wildcards and ~negations are skipped."""
    found: dict[str, set[str]] = defaultdict(set)
    for line in text.splitlines():
        line = line.strip().lower()
        if not line or line.startswith(("!", "[", "@@")):
            continue
        if cosmetic := COSMETIC.match(line):
            sites = cosmetic[1].split(",")
        elif network := NETWORK.match(line):
            if HOST.match(network[1]):
                found[network[1]].add("blocked")
            sites = [site for option in SITES.findall(line) for site in option.split("|")]
        else:
            continue
        for site in sites:
            if HOST.match(site):
                found[site].add("site")
    return found


def is_protected(host: str, protected: list[str]) -> bool:
    return any(host == domain or host.endswith(f".{domain}") for domain in protected)


def exists(host: str, tries: int = 3) -> bool:
    """False only when every retry, with and without www, answers NXDOMAIN; DNS trouble keeps the host."""
    for attempt in range(tries):
        for name in (host, f"www.{host}"):
            try:
                socket.getaddrinfo(name, None)
            except socket.gaierror as err:
                if err.errno != socket.EAI_NONAME:
                    return True
            except UnicodeError:  # a label the resolver cannot even encode
                return False
            else:
                return True
        if attempt < tries - 1:
            time.sleep(0.5)
    return False


def classify(host: str, kinds: set[str], protected: list[str], resolves, covered) -> str:
    if is_protected(host, protected):
        return "protected"
    if not resolves(host):
        return "gone"
    if "blocked" in kinds and covered(host):
        return "covered"
    return "lead"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lists", nargs="+", type=Path, help="filter lists to read, one name per file stem")
    parser.add_argument("--ref", nargs="*", default=[], help="reference lists that already block hosts")
    parser.add_argument("--protected", type=Path, default=ROOT / "src/allowlist/protected-domains.txt")
    parser.add_argument("--engine", default=str(ROOT / "tools/engine_eval/target/release/engine_eval"))
    parser.add_argument("--out", type=Path, default=Path(".cache/leads.tsv"))
    args = parser.parse_args(argv)

    seen: dict[str, dict] = {}
    for path in args.lists:
        for host, kinds in hosts_in(path.read_text(encoding="utf-8", errors="replace")).items():
            entry = seen.setdefault(host, {"kinds": set(), "lists": set()})
            entry["kinds"] |= kinds
            entry["lists"].add(path.stem)
    protected = [
        line.strip().lower()
        for line in args.protected.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("!")
    ]

    reference = Reference(args.engine, args.ref) if args.ref else None

    def covered(host: str) -> bool:
        return reference is not None and any(
            reference.is_ad(f"https://{host}/", THIRD_PARTY_SOURCE, kind) for kind in ("script", "image")
        )

    try:
        with ThreadPoolExecutor(4) as pool:  # more threads made the resolver answer NXDOMAIN for live hosts
            alive = dict(zip(seen, pool.map(exists, seen), strict=True))
        status = {
            host: classify(host, entry["kinds"], protected, alive.__getitem__, covered)
            for host, entry in seen.items()
        }
    finally:
        if reference is not None:
            reference.close()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        "".join(
            f"{host}\t{','.join(sorted(seen[host]['kinds']))}\t{','.join(sorted(seen[host]['lists']))}\t{status[host]}\n"
            for host in sorted(seen)
        ),
        encoding="utf-8",
    )
    counts = Counter(status.values())
    kept = Counter(kind for host, entry in seen.items() if status[host] == "lead" for kind in entry["kinds"])
    print(f"{len(seen)} hosts: " + ", ".join(f"{n} {name}" for name, n in counts.most_common()))
    print(f"leads by kind: {dict(kept)}; written to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
