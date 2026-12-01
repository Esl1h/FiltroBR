"""Crawls Brazilian sites with headless Chromium under several list configurations and records
requests, blocking decisions and page metrics as JSON, one file per site.

Policy: identifiable user agent, robots.txt respected, one page load per second per host, a fresh
browser context (no cookies) for every load, no login. Lists are applied with adblock-rust through
tools/engine_eval: network rules abort requests, cosmetic hide selectors are injected as CSS.
Procedural cosmetic rules and scriptlets are not applied, so results understate what a real
browser blocks. Needs the playwright package, its Chromium and the engine_eval binary.

Usage: python3 tools/crawl/crawl.py --config none= --config recommended=a.txt,b.txt --out crawl/
"""

import argparse
import asyncio
import csv
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib import robotparser
from urllib.parse import urldefrag, urlparse

try:
    from playwright.async_api import Error as PlaywrightError
    from playwright.async_api import async_playwright
except ImportError:  # the pure helpers below work without it; run() says so
    async_playwright = None
    PlaywrightError = Exception

USER_AGENT = "FiltroBR-crawler (+https://github.com/Esl1h/FiltroBR)"
SKIP_CATEGORIES = {"governo", "bancos"}  # protected: never blocked, so nothing to measure
RULE_DIRS = ("ads", "annoyances")
# Cosmetic operators a browser's querySelectorAll cannot evaluate.
PROCEDURAL = ("has-text", "matches-css", "matches-attr", "matches-media", "matches-path", "min-text-length")
PROCEDURAL += ("xpath", "upward", "watch-attr", "others", "remove", "-abp-")
FILE_EXTENSION = re.compile(r"\.(pdf|jpe?g|png|gif|webp|svg|zip|mp[34]|xml|json)$", re.IGNORECASE)

CLS_JS = """
window.__cls = 0;
try {
  new PerformanceObserver(list => {
    for (const e of list.getEntries()) if (!e.hadRecentInput) window.__cls += e.value;
  }).observe({type: 'layout-shift', buffered: true});
} catch (e) {}
"""

CLASSES_IDS_JS = """() => [
  [...new Set([...document.querySelectorAll('[class]')].flatMap(e => [...e.classList]))].slice(0, 5000),
  [...new Set([...document.querySelectorAll('[id]')].map(e => e.id).filter(Boolean))].slice(0, 5000),
]"""

HIDE_JS = """css => {
  const sheet = new CSSStyleSheet();
  sheet.replaceSync(css);
  document.adoptedStyleSheets = [...document.adoptedStyleSheets, sheet];
}"""

METRICS_JS = r"""selectors => {
  const vw = innerWidth, vh = innerHeight;
  const shown = e => {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && s.opacity !== '0';
  };
  const covers = e => {
    const r = e.getBoundingClientRect();
    const w = Math.min(r.right, vw) - Math.max(r.left, 0), h = Math.min(r.bottom, vh) - Math.max(r.top, 0);
    return w > 0 && h > 0 && (w * h) / (vw * vh) >= 0.25;
  };
  const locked = e => ['overflow', 'overflowY'].some(p => getComputedStyle(e)[p] === 'hidden');
  // Boxes of a standard ad size that still show after the lists ran, with an ad-like name or an iframe.
  const sizes = [[300, 250], [336, 280], [728, 90], [970, 250], [970, 90], [320, 50], [320, 100], [300, 600], [160, 600], [468, 60]];
  const marker = /(^|[\s_-])(ad|ads|adv|advert\w*|banner|publicidade|publicitari\w*|patroc\w*|sponsor\w*|gpt)($|[\s_-])|adsbygoogle/i;
  const frameOf = e => e.tagName === 'IFRAME' ? e : e.querySelector('iframe');
  const boxes = [...document.querySelectorAll('iframe, ins, div, aside')].filter(e => {
    const r = e.getBoundingClientRect();
    return shown(e) && sizes.some(([w, h]) => Math.abs(r.width - w) <= 2 && Math.abs(r.height - h) <= 2) &&
      (frameOf(e) || marker.test(e.id + ' ' + String(e.className)));
  });
  const describe = e => e.id ? '#' + CSS.escape(e.id) :
    e.tagName.toLowerCase() + [...e.classList].slice(0, 3).map(c => '.' + CSS.escape(c)).join('');
  const slots = boxes.filter(e => !boxes.some(o => o !== e && o.contains(e))).slice(0, 20).map(e => {
    const r = e.getBoundingClientRect(), frame = frameOf(e);
    return {
      selector: describe(e), width: Math.round(r.width), height: Math.round(r.height),
      frame: frame ? frame.src.slice(0, 200) : null,
    };
  });
  const overlays = [...document.querySelectorAll('body *')].filter(e => {
    const p = getComputedStyle(e).position;
    return (p === 'fixed' || p === 'sticky') && shown(e) && covers(e);
  });
  const matches = {};
  for (const sel of selectors) {
    try { matches[sel] = [...document.querySelectorAll(sel)].filter(shown).length; }
    catch (e) { matches[sel] = -1; }
  }
  return {
    text: document.body ? document.body.innerText.length : 0,
    scroll_locked: (locked(document.documentElement) || locked(document.body)) &&
      document.documentElement.scrollHeight > vh,
    overlays: overlays.length,
    overlay_details: overlays.slice(0, 5).map(e => ({
      selector: describe(e), text: e.innerText.replace(/\s+/g, ' ').trim().slice(0, 120),
    })),
    cls: Math.round((window.__cls || 0) * 1000) / 1000,
    slots,
    matches,
  };
}"""

LINKS_JS = "() => [...document.querySelectorAll('a[href]')].map(a => a.href)"


def read_sites(path: Path, max_bucket: int) -> list[str]:
    """Origins up to max_bucket, in file order, leaving out protected categories."""
    with path.open(encoding="utf-8", newline="") as handle:
        return [
            row["origin"]
            for row in csv.DictReader(handle)
            if int(row["rank_bucket"]) <= max_bucket and row["categoria"] not in SKIP_CATEGORIES
        ]


def load_rules(src_dir: Path) -> list[tuple[list[str], str]]:
    """(domains, selector) for each plain CSS cosmetic hide rule; procedural ones are left out."""
    rules = []
    for sub in RULE_DIRS:
        for path in sorted((src_dir / sub).glob("*.txt")):
            for line in path.read_text(encoding="utf-8").splitlines():
                domains, sep, selector = line.partition("##")
                if not sep or not domains or domains.startswith(("!", "#", "@", "|", "/")):
                    continue
                if selector.startswith("+js("):
                    continue
                selector = re.sub(r":style\(.*\)$", "", selector).strip()
                if selector and not any(f":{name}" in selector for name in PROCEDURAL):
                    rules.append((domains.lower().split(","), selector))
    return rules


def under(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)


def selectors_for(host: str, rules: list[tuple[list[str], str]]) -> list[str]:
    """Selectors whose domain list includes host and does not exclude it with ~."""
    found = []
    for domains, selector in rules:
        included = any(under(host, d) for d in domains if not d.startswith("~"))
        excluded = any(under(host, d[1:]) for d in domains if d.startswith("~"))
        if included and not excluded and selector not in found:
            found.append(selector)
    return found


def pick_links(home: str, hrefs: list[str], count: int = 2) -> list[str]:
    """First same-site links that look like an article or product page, without fragments."""
    base = (urlparse(home).hostname or "").removeprefix("www.")
    picked: list[str] = []
    for href in hrefs:
        url = urldefrag(href)[0]
        parts = urlparse(url)
        segments = [s for s in parts.path.split("/") if s]
        if parts.scheme not in ("http", "https") or not parts.hostname or not under(parts.hostname, base):
            continue
        slug_like = segments and ("-" in segments[-1] and len(segments[-1]) >= 15)
        looks_like_page = (len(segments) >= 2 or slug_like) and not FILE_EXTENSION.search(parts.path)
        if looks_like_page and url not in picked and url.rstrip("/") != home.rstrip("/"):
            picked.append(url)
        if len(picked) == count:
            break
    return picked


def fetch_robots(origin: str) -> robotparser.RobotFileParser:
    parser = robotparser.RobotFileParser()
    request = urllib.request.Request(origin.rstrip("/") + "/robots.txt", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=15) as resp:
            parser.parse(resp.read(1_000_000).decode("utf-8", errors="replace").splitlines())
    except urllib.error.HTTPError as err:
        # A missing or forbidden robots.txt follows the usual convention: 4xx allows, 5xx disallows.
        parser.parse([] if 400 <= err.code < 500 else ["User-agent: *", "Disallow: /"])
        err.close()
    except (urllib.error.URLError, TimeoutError, OSError):
        parser.parse([])  # unreachable: the page load will report the real failure
    return parser


class Engine:
    """One engine_eval process. Questions are serialized because answers come back in order."""

    def __init__(self, process: asyncio.subprocess.Process):
        self.process = process
        self.lock = asyncio.Lock()

    @classmethod
    async def start(cls, binary: str, lists: list[str]) -> "Engine":
        # A cosmetic answer can list thousands of selectors on one line; the default limit is 64 KiB.
        process = await asyncio.create_subprocess_exec(
            binary, *lists, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, limit=1 << 26
        )
        return cls(process)

    async def ask(self, *fields: str) -> str:
        line = "\t".join(f.replace("\t", "%09").replace("\n", "%0A") for f in fields) + "\n"
        async with self.lock:
            self.process.stdin.write(line.encode())
            await self.process.stdin.drain()
            return (await self.process.stdout.readline()).decode().rstrip("\n")

    async def blocked(self, url: str, source: str, kind: str) -> bool:
        return await self.ask("N", url, source, kind) == "1"

    async def hide(self, url: str, classes: list[str], ids: list[str]) -> list[str]:
        reply = await self.ask("C", url, " ".join(classes), " ".join(ids))
        return [] if not reply or reply.startswith("E\t") else reply.split("\x1f")

    async def close(self) -> None:
        self.process.stdin.close()
        await self.process.wait()


def css_for(selectors: list[str]) -> str:
    return "\n".join(f"{s}{{display:none!important}}" for s in selectors if not re.search(r"[{}\n]", s))


async def visit(browser, url: str, engine: Engine | None, selectors: list[str], args) -> dict:
    """Load url once in a fresh context. Returns the record, plus 'links' for the home page."""
    record = {"url": url, "error": None, "status": None, "requests": [], "cosmetic_selectors": 0}
    context = await browser.new_context(
        user_agent=USER_AGENT,
        locale="pt-BR",
        timezone_id="America/Sao_Paulo",
        viewport={"width": 1366, "height": 768},
    )
    errors = 0

    def on_console(message):
        nonlocal errors
        errors += message.type == "error"

    async def on_route(route):
        request = route.request
        kind = request.resource_type
        top_level = kind == "document" and request.frame.parent_frame is None
        if kind == "document" and not top_level:
            kind = "subdocument"
        if not request.url.startswith(("http://", "https://")):
            await route.continue_()
            return
        is_blocked = not top_level and engine is not None and await engine.blocked(request.url, url, kind)
        record["requests"].append({"url": request.url[:2000], "type": kind, "blocked": is_blocked})
        await (route.abort("blockedbyclient") if is_blocked else route.continue_())

    try:
        await context.add_init_script(CLS_JS)
        page = await context.new_page()
        page.on("console", on_console)
        await page.route("**/*", on_route)
        response = await page.goto(url, wait_until="load", timeout=args.timeout * 1000)
        record["status"] = response.status if response else None
        await page.wait_for_timeout(args.settle * 1000)
        if engine is not None:
            # A navigation race can make Playwright return None here.
            probe = await page.evaluate(CLASSES_IDS_JS)
            classes, ids = probe if isinstance(probe, (list, tuple)) else ([], [])
            hidden = await engine.hide(url, classes, ids)
            record["cosmetic_selectors"] = len(hidden)
            await page.evaluate(HIDE_JS, css_for(hidden))
        record["metrics"] = await page.evaluate(METRICS_JS, selectors)
        record["metrics"]["console_errors"] = errors
        record["links"] = await page.evaluate(LINKS_JS)
    except PlaywrightError as err:
        record["error"] = str(err).splitlines()[0][:200]
    finally:
        await context.close()
    return record


async def crawl_site(browser, origin: str, configs: dict, engines: dict, rules: list, args) -> dict:
    """All configurations over the home page and two internal pages found on the first load."""
    robots = await asyncio.to_thread(fetch_robots, origin)
    home = origin.rstrip("/") + "/"
    result = {"origin": origin, "skipped": None, "pages": []}
    if not robots.can_fetch(USER_AGENT, home):
        result["skipped"] = "robots.txt"
        return result

    urls = [home]
    for number, config in enumerate(configs):
        index = 0
        while index < len(urls):
            url = urls[index]
            selectors = selectors_for(urlparse(url).hostname or "", rules)
            record = await visit(browser, url, engines.get(config), selectors, args)
            links = record.pop("links", [])
            if number == 0 and index == 0:
                urls += [u for u in pick_links(home, links) if robots.can_fetch(USER_AGENT, u)]
            record["config"] = config
            result["pages"].append(record)
            index += 1
            await asyncio.sleep(args.delay)
    return result


def parse_configs(values: list[str]) -> dict[str, list[str]]:
    configs = {}
    for value in values:
        name, sep, lists = value.partition("=")
        if not name or not sep or name in configs:
            raise ValueError(f"--config must be NAME=list1,list2 (empty for none), once per name: {value!r}")
        configs[name] = [path for path in lists.split(",") if path]
    return configs


async def run(args) -> int:
    if async_playwright is None:
        print("error: the playwright package is not installed", file=sys.stderr)
        return 2
    configs = parse_configs(args.config)
    sites = read_sites(args.sites, args.max_bucket)
    index, total = (int(n) for n in args.shard.split("/"))
    sites = [s for i, s in enumerate(sites) if i % total == index][: args.limit]
    if not sites:
        print("error: no sites to crawl", file=sys.stderr)
        return 2
    rules = load_rules(args.src)
    args.out.mkdir(parents=True, exist_ok=True)

    engines = {name: await Engine.start(args.engine, lists) for name, lists in configs.items() if lists}
    gate = asyncio.Semaphore(args.workers)
    try:
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch()

            async def work(origin: str) -> None:
                async with gate:
                    try:
                        result = await crawl_site(browser, origin, configs, engines, rules, args)
                    except Exception as err:  # noqa: BLE001; isolation is the point: one bad site must not kill the shard
                        result = {"origin": origin, "skipped": f"error: {str(err)[:150]}", "pages": []}
                host = urlparse(origin).hostname
                (args.out / f"{host}.json").write_text(
                    json.dumps(result, ensure_ascii=False), encoding="utf-8"
                )

            await asyncio.gather(*(work(origin) for origin in sites))
            await browser.close()
    finally:
        for engine in engines.values():
            await engine.close()
    print(f"{len(sites)} sites crawled into {args.out}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", action="append", required=True, metavar="NAME=LISTS")
    parser.add_argument("--sites", type=Path, default=Path("data/top-sites-br.csv"))
    parser.add_argument("--max-bucket", type=int, default=10000)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--shard", default="0/1", help="I/N: crawl every Nth site starting at I")
    parser.add_argument("--src", type=Path, default=Path("src"))
    parser.add_argument("--engine", default="tools/engine_eval/target/release/engine_eval")
    parser.add_argument("--out", type=Path, default=Path("crawl"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--settle", type=float, default=3, help="seconds to wait after load")
    parser.add_argument("--delay", type=float, default=1, help="seconds between page loads of one site")
    parser.add_argument("--timeout", type=int, default=30, help="page load timeout in seconds")
    try:
        return asyncio.run(run(parser.parse_args()))
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
