#!/usr/bin/env python3
"""Turns third-party filter lists into leads: hosts worth investigating, never rules to copy.

Only host names leave a list; rule text is dropped on purpose, because most of these lists
carry no license that lets us reuse it (see docs/LEADS.md). Each host ends with one status:
protected (never blocked), gone (NXDOMAIN on every retry), covered (the reference lists
already block it) or lead. A host is "blocked" when a rule blocks all of it (`||host^` with
plain resource options), "partial" when the rule only covers a path or carries other options,
and "site" when it is only where a cosmetic or domain= rule applies. Only "blocked" can
become a host rule; blocking the whole host of a "partial" lead would break sites.
With --crawl, each lead also gets the number of sites that requested it from a third party
and how many of those requests no reference list blocks: the real test of a host lead, because
`covered` only probes the host root and misses hosts blocked by path rules.
Usage: tools/leads.py LIST... [--ref LIST ...] [--crawl DIR] [--out FILE]
"""

import argparse
import re
import socket
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "crawl"))

from coverage import Reference, load_results

HOST = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")
NETWORK = re.compile(r"^\|\|([^^/:$|*]+)(.*)$")
COSMETIC = re.compile(r"^([^#]+)#[?$%]?#")
SITES = re.compile(r"[$,]domain=([^,]+)")
# Options that only narrow what a whole-host rule blocks; any other (domain=, csp, removeparam)
# makes the rule partial.
PLAIN_OPTIONS = frozenset(
    [
        "third-party",
        "3p",
        "script",
        "image",
        "stylesheet",
        "subdocument",
        "xmlhttprequest",
        "xhr",
        "popup",
        "ping",
        "media",
        "font",
        "other",
        "important",
        "all",
        "object",
        "websocket",
        "document",
    ]
)
THIRD_PARTY_SOURCE = "https://example.com.br/"


def kind_of(rest: str) -> str:
    """What follows `||host` decides whether the rule blocks the whole host."""
    pattern, _, options = rest.partition("$")
    plain = all(option.lstrip("~") in PLAIN_OPTIONS for option in options.split(",") if option)
    return "blocked" if pattern in ("^", "^|") and plain else "partial"


def hosts_in(text: str) -> dict[str, set[str]]:
    """Host -> {"blocked", "partial", "site"}. Exceptions, generic rules, wildcards and ~negations are skipped."""
    found: dict[str, set[str]] = defaultdict(set)
    for line in text.splitlines():
        line = line.strip().lower()
        if not line or line.startswith(("!", "[", "@@")):
            continue
        if cosmetic := COSMETIC.match(line):
            sites = cosmetic[1].split(",")
        elif network := NETWORK.match(line):
            if HOST.match(network[1]):
                found[network[1]].add(kind_of(network[2]))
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


def seen_in(results: list[dict], hosts: set[str], is_ad) -> dict[str, dict]:
    """Host -> sites that requested it from a third party, and its requests no reference list blocks."""
    found: dict[str, dict] = {}
    for site in results:
        for page in site["pages"]:
            if page.get("error") or (page.get("status") or 0) >= 400:  # an error page says nothing
                continue
            page_host = urlparse(page["url"]).hostname or ""
            for request in page["requests"]:
                labels = (urlparse(request["url"]).hostname or "").split(".")
                for index in range(len(labels) - 1):
                    host = ".".join(labels[index:])
                    if host in hosts and not is_protected(page_host, [host]):
                        entry = found.setdefault(host, {"sites": set(), "open": 0})
                        entry["sites"].add(page_host)
                        entry["open"] += not is_ad(request["url"], page["url"], request["type"])
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lists", nargs="+", type=Path, help="filter lists to read, one name per file stem")
    parser.add_argument("--ref", nargs="*", default=[], help="reference lists that already block hosts")
    parser.add_argument("--crawl", type=Path, help="crawl.py output directory, needs --ref")
    parser.add_argument("--protected", type=Path, default=ROOT / "src/allowlist/protected-domains.txt")
    parser.add_argument("--engine", default=str(ROOT / "tools/engine_eval/target/release/engine_eval"))
    parser.add_argument("--out", type=Path, default=Path(".cache/leads.tsv"))
    args = parser.parse_args(argv)
    if args.crawl and not args.ref:
        parser.error("--crawl needs --ref")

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
        evidence = {}
        if args.crawl:
            leads = {host for host, state in status.items() if state == "lead"}
            evidence = seen_in(load_results(args.crawl), leads, reference.is_ad)
    finally:
        if reference is not None:
            reference.close()

    args.out.parent.mkdir(parents=True, exist_ok=True)

    def row(host: str) -> str:
        found = evidence.get(host, {"sites": (), "open": 0})
        fields = [
            host,
            ",".join(sorted(seen[host]["kinds"])),
            ",".join(sorted(seen[host]["lists"])),
            status[host],
        ]
        return "\t".join([*fields, str(len(found["sites"])), str(found["open"])]) + "\n"

    args.out.write_text("".join(row(host) for host in sorted(seen)), encoding="utf-8")
    counts = Counter(status.values())
    kept = Counter(kind for host, entry in seen.items() if status[host] == "lead" for kind in entry["kinds"])
    print(f"{len(seen)} hosts: " + ", ".join(f"{n} {name}" for name, n in counts.most_common()))
    print(f"leads by kind: {dict(kept)}; written to {args.out}")
    if args.crawl:
        print(
            f"{len(evidence)} leads requested in the crawl, {sum(1 for e in evidence.values() if e['open'])} with open requests"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
