"""Builds the Brazilian top-sites CSV from the public CrUX global top list (origin, rank bucket).

Brazil is approximated by the .br ccTLD plus the brands in data/br-brands.txt: the per-country CrUX
tables need a BigQuery credential. Also writes protected-domain suggestions (banks and government).
Usage: python3 tools/coverage/top_sites.py
"""

import argparse
import csv
import gzip
import io
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

SOURCE = "https://raw.githubusercontent.com/zakird/crux-top-lists/main/data/global/current.csv.gz"
USER_AGENT = "FiltroBR-coverage (+https://github.com/Esl1h/FiltroBR)"
MAX_BYTES = 100_000_000  # the real list is ~25 MB unpacked; a larger stream is not that list

GOV_SUFFIXES = (".gov.br", ".jus.br", ".leg.br", ".mp.br", ".mil.br", ".def.br")

# First match wins; each keyword is a substring of the host. A heuristic, not a classifier:
# a host that matches nothing is "outros".
KEYWORDS = (
    (
        "bancos",
        ("itau", "bradesco", "santander", "nubank", "banco", "bank", "sicredi", "sicoob", "bb.com.br"),
    ),
    ("financas", ("infomoney", "investing", "dinheiro", "moneytimes", "suno", "financ")),
    (
        "ecommerce",
        ("mercadolivre", "amazon", "magazineluiza", "americanas", "casasbahia", "shopee", "olx", "kabum"),
    ),
    ("automotivo", ("webmotors", "icarros", "quatrorodas", "autoesporte", "fipe", "carros")),
    ("receitas", ("receita", "tudogostoso", "panelinha", "cybercook")),
    ("tecnologia", ("tecnoblog", "tecmundo", "canaltech", "olhardigital", "tudocelular", "adrenaline")),
    ("esportes", ("esporte", "ge.globo", "lance.com.br", "placar", "cartola", "futebol")),
    ("entretenimento", ("omelete", "adorocinema", "globoplay", "letras.mus.br", "cifraclub", "gshow")),
    (
        "noticias",
        ("noticia", "news", "jornal", "folha", "estadao", "cnnbrasil", "g1.globo", "oglobo", "exame")
        + ("r7.com", "metropoles", "poder360", "gazeta", "correio", "veja.abril"),
    ),
)


def load(source: str) -> str:
    if source.startswith(("http://", "https://")):
        request = urllib.request.Request(source, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=120) as resp:
            data = resp.read()
    else:
        data = Path(source).read_bytes()
    if data[:2] == b"\x1f\x8b":
        data = gzip.GzipFile(fileobj=io.BytesIO(data)).read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError(f"{source}: more than {MAX_BYTES} bytes once unpacked")
    return data.decode("utf-8")


def read_list(path: Path) -> list[str]:
    """Lowercased domains from a file with # or ! comments."""
    lines = (line.strip().lower() for line in path.read_text(encoding="utf-8").splitlines())
    return [line for line in lines if line and not line.startswith(("#", "!"))]


def under(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)


def categorize(host: str) -> str:
    if any(host.endswith(suffix) or host == suffix[1:] for suffix in GOV_SUFFIXES):
        return "governo"
    for category, words in KEYWORDS:
        if any(word in host for word in words):
            return category
    return "outros"


def select(text: str, brands: list[str], max_bucket: int) -> list[tuple[str, int, str]]:
    """(origin, rank bucket, category) for every .br or brand origin up to max_bucket, sorted."""
    reader = csv.reader(io.StringIO(text))
    if next(reader, None) != ["origin", "rank"]:
        raise ValueError("unexpected header: the CrUX list must start with origin,rank")
    rows = set()
    for origin, rank in reader:
        host = urlparse(origin).hostname
        if not host or int(rank) > max_bucket:
            continue
        host = host.lower()
        if host.endswith(".br") or any(under(host, brand) for brand in brands):
            rows.add((origin, int(rank), categorize(host)))
    if not rows:
        raise ValueError("no .br or brand origins found: the list format may have changed")
    return sorted(rows, key=lambda row: (row[1], row[0]))


def suggestions(rows: list[tuple[str, int, str]], protected: list[str]) -> list[str]:
    """Bank and government domains not yet protected: the government suffix, or the bank host."""
    found = set()
    for origin, _, category in rows:
        host = urlparse(origin).hostname.lower().removeprefix("www.")
        if category == "governo":
            host = next(s[1:] for s in GOV_SUFFIXES if host.endswith(s) or host == s[1:])
        elif category != "bancos":
            continue
        if not any(under(host, p) for p in protected):
            found.add(host)
    # A suggestion that sits under another one adds nothing to review.
    return sorted(h for h in found if not any(h != other and under(h, other) for other in found))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", default=SOURCE, help="URL or local .csv/.csv.gz of origin,rank")
    parser.add_argument("--brands", type=Path, default=Path("data/br-brands.txt"))
    parser.add_argument("--protected", type=Path, default=Path("src/allowlist/protected-domains.txt"))
    parser.add_argument("--max-bucket", type=int, default=50000)
    parser.add_argument("--out", type=Path, default=Path("data/top-sites-br.csv"))
    parser.add_argument("--suggestions", type=Path, default=Path("data/protected-suggestions.txt"))
    args = parser.parse_args()

    try:
        rows = select(load(args.source), read_list(args.brands), args.max_bucket)
    except (OSError, urllib.error.URLError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    found = suggestions(rows, read_list(args.protected))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["origin", "rank_bucket", "categoria"])
        writer.writerows(rows)
    header = [
        "! === protected-domain suggestions ===",
        "! Banks and government hosts found in the top list that protected-domains.txt does not cover.",
        "! Generated by tools/coverage/top_sites.py. Review by hand and add through a pull request, never automatically.",
    ]
    args.suggestions.write_text("\n".join(header + found) + "\n", encoding="utf-8")
    print(f"{len(rows)} origins up to bucket {args.max_bucket}, {len(found)} protected-domain suggestions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
