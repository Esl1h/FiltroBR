"""Turns crawl records into coverage numbers: how often pages stay free of known ad requests,
overlays and scroll locks under each list configuration, what FiltroBR adds on top of the
recommended lists, possible breakage, and selectors that never matched.

A request counts as a known ad request when the reference lists (every upstream list) block it and
the configuration under test did not. Usage:
python3 tools/crawl/coverage.py --crawl crawl/ --reference lists/a.txt lists/b.txt --out docs/COVERAGE.md
"""

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

NONE, BASE, WITH = "none", "recommended", "filtrobr"
TEXT_DROP = 0.8  # the plan flags a main-text drop above 20%


class Reference:
    """The reference lists behind an engine_eval process, with answers cached per request."""

    def __init__(self, binary: str, lists: list[str]):
        self.process = subprocess.Popen(
            [binary, *lists], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8"
        )
        self.cache: dict[tuple[str, str, str], bool] = {}

    def is_ad(self, url: str, source: str, kind: str) -> bool:
        key = (url, source, kind)
        if key not in self.cache:
            self.process.stdin.write(f"N\t{url}\t{source}\t{kind}\n".replace("\r", ""))
            self.process.stdin.flush()
            self.cache[key] = self.process.stdout.readline().rstrip("\n") == "1"
        return self.cache[key]

    def close(self) -> None:
        self.process.stdin.close()
        self.process.wait()
        self.process.stdout.close()


def load_results(directory: Path) -> list[dict]:
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(directory.glob("*.json"))]


def summarize(results: list[dict], is_ad) -> dict:
    """Numbers per configuration, the FiltroBR gain over BASE, breakage and selector matches."""
    per_config: dict[str, dict] = defaultdict(lambda: defaultdict(int))
    by_url: dict[str, dict[str, dict]] = defaultdict(dict)
    best_match: dict[str, int] = {}
    for site in results:
        for page in site["pages"]:
            stats = per_config[page["config"]]
            metrics = page.get("metrics")
            if not metrics or (page.get("status") or 0) >= 400:  # an error page says nothing about ads
                stats["failed"] += 1
                continue
            by_url[page["url"]][page["config"]] = page
            ads = sum(
                1 for r in page["requests"] if not r["blocked"] and is_ad(r["url"], page["url"], r["type"])
            )
            stats["pages"] += 1
            stats["ad_requests"] += ads
            stats["clean_of_ads"] += ads == 0
            stats["no_overlay"] += metrics["overlays"] == 0
            stats["no_scroll_lock"] += not metrics["scroll_locked"]
            if page["config"] == NONE:
                for selector, count in metrics["matches"].items():
                    best_match[selector] = max(best_match.get(selector, -1), count)

    gain = {"pages": 0, "pages_with_elements": 0, "elements": 0}
    breakage = []
    for url, configs in sorted(by_url.items()):
        if BASE in configs and WITH in configs:
            before, after = configs[BASE]["metrics"], configs[WITH]["metrics"]
            left = sum(n for n in before["matches"].values() if n > 0)
            gain["pages"] += 1
            gain["pages_with_elements"] += left > 0
            gain["elements"] += left
            if before["text"] and after["text"] < TEXT_DROP * before["text"]:
                breakage.append({"url": url, "reason": "texto principal caiu mais de 20%"})
            if after["scroll_locked"] and not before["scroll_locked"]:
                breakage.append({"url": url, "reason": "scroll travado só com o FiltroBR"})
            if after["console_errors"] > before["console_errors"]:
                breakage.append({"url": url, "reason": "erros de console novos com o FiltroBR"})

    return {
        "configs": {name: dict(stats) for name, stats in sorted(per_config.items())},
        "gain": gain,
        "breakage": breakage,
        "dead_selectors": sorted(s for s, n in best_match.items() if n == 0),
        "invalid_selectors": sorted(s for s, n in best_match.items() if n < 0),
        "skipped_by_robots": sorted(r["origin"] for r in results if r["skipped"]),
    }


def percent(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "sem dados"


def render(summary: dict) -> str:
    lines = [
        "# Cobertura",
        "",
        "Gerado por `tools/crawl/coverage.py` a partir de um crawl; não edite à mão.",
        "",
        "## Como foi medido",
        "",
        "- Chromium headless, uma carga por página, sem cookies, com user agent identificável e respeitando o robots.txt. Cada site: página inicial e até 2 páginas internas.",
        "- Três configurações: `none` (sem listas), `recommended` (AdGuard Spanish/Portuguese, EasyList e EasyPrivacy) e `filtrobr` (as recomendadas mais o FiltroBR).",
        "- Anúncio conhecido: requisição que alguma lista upstream bloquearia e que a configuração não bloqueou.",
        "- O motor é o adblock-rust, que não é o Brave: regras de rede e seletores de esconder são aplicados; regras procedurais (`:style()`, `:has-text()`) e scriptlets não são, então o resultado subestima o que um navegador real bloqueia.",
        "",
        "## Resultado por configuração",
        "",
    ]
    for name, stats in summary["configs"].items():
        pages = stats.get("pages", 0)
        lines += [
            f"### {name}",
            "",
            f"- Páginas medidas: {pages} (falhas de carga: {stats.get('failed', 0)})",
            f"- Sem requisições a anúncios conhecidos: {percent(stats.get('clean_of_ads', 0), pages)}",
            f"- Requisições a anúncios conhecidos por página, em média: {stats.get('ad_requests', 0) / pages:.1f}"
            if pages
            else "- Requisições a anúncios conhecidos por página, em média: sem dados",
            f"- Sem sobreposição cobrindo 25% ou mais da tela: {percent(stats.get('no_overlay', 0), pages)}",
            f"- Sem scroll travado: {percent(stats.get('no_scroll_lock', 0), pages)}",
            "",
        ]
    gain = summary["gain"]
    lines += [
        "## Ganho do FiltroBR sobre as listas recomendadas",
        "",
        f"- Páginas comparadas: {gain['pages']}",
        f"- Páginas onde sobrava ao menos um elemento visível que as regras do FiltroBR escondem: {gain['pages_with_elements']} ({percent(gain['pages_with_elements'], gain['pages'])})",
        f"- Elementos visíveis que o FiltroBR esconde a mais: {gain['elements']}",
        "",
        "## Possíveis quebras",
        "",
    ]
    lines += [f"- {b['url']}: {b['reason']}" for b in summary["breakage"]] or ["- Nenhuma."]
    lines += ["", "## Seletores sem nenhum elemento visível neste crawl", ""]
    lines += [f"- `{s}`" for s in summary["dead_selectors"]] or ["- Nenhum."]
    if summary["invalid_selectors"]:
        lines += ["", "## Seletores que o navegador não avalia (`querySelectorAll` falhou)", ""]
        lines += [f"- `{s}`" for s in summary["invalid_selectors"]]
    if summary["skipped_by_robots"]:
        lines += ["", "## Sites pulados pelo robots.txt", ""]
        lines += [f"- {urlparse(o).hostname}" for o in summary["skipped_by_robots"]]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--crawl", type=Path, default=Path("crawl"))
    parser.add_argument("--reference", nargs="+", required=True, help="upstream lists used as the reference")
    parser.add_argument("--engine", default="tools/engine_eval/target/release/engine_eval")
    parser.add_argument("--out", type=Path, default=Path("docs/COVERAGE.md"))
    parser.add_argument("--json", type=Path, default=None, help="also write the numbers as JSON")
    args = parser.parse_args()

    results = load_results(args.crawl)
    if not results:
        print(f"error: no crawl records in {args.crawl}", file=sys.stderr)
        return 2
    try:
        reference = Reference(args.engine, args.reference)
    except OSError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    try:
        summary = summarize(results, reference.is_ad)
    finally:
        reference.close()
    args.out.write_text(render(summary), encoding="utf-8")
    if args.json:
        args.json.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{sum(c.get('pages', 0) for c in summary['configs'].values())} pages summarized into {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
