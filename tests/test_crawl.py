"""Tests for tools/crawl/crawl.py. The browser test needs playwright, its Chromium and the built
tools/engine_eval binary, and is skipped without them. Run from the repo root:
python3 -m unittest discover -s tests -p 'test_*.py'
"""

import argparse
import asyncio
import contextlib
import http.server
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from typing import ClassVar

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "crawl"))

import crawl

ENGINE = ROOT / "tools" / "engine_eval" / "target" / "release" / "engine_eval"
LIST = ROOT / "tests" / "fixtures" / "crawl-list.txt"


class Handler(http.server.BaseHTTPRequestHandler):
    """Serves the site on one port and the 'third party' on another; routes come from the class."""

    routes: ClassVar[dict] = {}

    def do_GET(self):
        status, ctype, body = self.routes.get(self.path, (404, "text/plain", b"not found"))
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@contextlib.contextmanager
def serving(routes: dict):
    handler = type("H", (Handler,), {"routes": routes})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()


class Pure(unittest.TestCase):
    def test_read_sites_respects_bucket_and_skips_protected_categories(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sites.csv"
            path.write_text(
                "origin,rank_bucket,categoria\n"
                "https://a.com.br,1000,noticias\n"
                "https://bank.com.br,1000,bancos\n"
                "https://gov.br,1000,governo\n"
                "https://b.com.br,50000,outros\n"
                "https://c.com.br,5000,outros\n"
            )
            self.assertEqual(crawl.read_sites(path, 10000), ["https://a.com.br", "https://c.com.br"])

    def test_load_rules_keeps_only_plain_css_hide_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            (src / "ads").mkdir()
            (src / "annoyances").mkdir()
            (src / "ads" / "a.txt").write_text(
                "! === a ===\n"
                "a.com,b.com##.ad\n"
                "a.com##.big:style(height: auto !important)\n"
                "a.com##.x:has-text(promo)\n"
                "a.com#@#.allowed\n"
                "a.com##+js(set-cookie, a, 1)\n"
                "||net.example^\n"
                "##.generic\n"
            )
            (src / "annoyances" / "b.txt").write_text('c.com##div[id^="x"]\n')
            self.assertEqual(
                crawl.load_rules(src),
                [(["a.com", "b.com"], ".ad"), (["a.com"], ".big"), (["c.com"], 'div[id^="x"]')],
            )

    def test_selectors_for_matches_subdomains_and_honours_exclusions(self):
        rules = [
            (["a.com"], ".one"),
            (["a.com", "~sub.a.com"], ".two"),
            (["b.com"], ".three"),
            (["a.com"], ".one"),
        ]
        self.assertEqual(crawl.selectors_for("www.a.com", rules), [".one", ".two"])
        self.assertEqual(crawl.selectors_for("sub.a.com", rules), [".one"])
        self.assertEqual(crawl.selectors_for("other.com", rules), [])

    def test_pick_links_takes_article_like_same_site_pages(self):
        hrefs = [
            "https://www.site.com.br/",
            "https://www.site.com.br/sobre",
            "https://other.com/politica/uma-materia-longa-aqui",
            "https://www.site.com.br/foto.jpg",
            "https://www.site.com.br/politica/primeira?x=1#topo",
            "https://noticias.site.com.br/uma-materia-bem-longa-mesmo",
            "https://www.site.com.br/esportes/terceira",
        ]
        self.assertEqual(
            crawl.pick_links("https://www.site.com.br/", hrefs),
            [
                "https://www.site.com.br/politica/primeira?x=1",
                "https://noticias.site.com.br/uma-materia-bem-longa-mesmo",
            ],
        )

    def test_parse_configs(self):
        self.assertEqual(
            crawl.parse_configs(["none=", "rec=a.txt,b.txt"]), {"none": [], "rec": ["a.txt", "b.txt"]}
        )
        for bad in (["none"], ["a=", "a="], ["=x"]):
            with self.assertRaises(ValueError):
                crawl.parse_configs(bad)

    def test_css_for_drops_selectors_that_could_break_out_of_the_rule(self):
        self.assertEqual(
            crawl.css_for([".a", ".b}body{x", ".c"]), ".a{display:none!important}\n.c{display:none!important}"
        )

    def test_robots_rules(self):
        cases = {"/robots.txt": (200, "text/plain", b"User-agent: *\nDisallow: /private\n")}
        with serving(cases) as server:
            parser = crawl.fetch_robots(f"http://127.0.0.1:{server.server_address[1]}")
        self.assertFalse(parser.can_fetch(crawl.USER_AGENT, "http://x/private/a"))
        self.assertTrue(parser.can_fetch(crawl.USER_AGENT, "http://x/public"))

        for status, allowed in ((404, True), (500, False)):
            with serving({"/robots.txt": (status, "text/plain", b"")}) as server:
                parser = crawl.fetch_robots(f"http://127.0.0.1:{server.server_address[1]}")
            self.assertEqual(parser.can_fetch(crawl.USER_AGENT, "http://x/a"), allowed, status)


def browser_available() -> bool:
    if crawl.async_playwright is None or not ENGINE.exists():
        return False
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            return Path(playwright.chromium.executable_path).exists()
    except (OSError, crawl.PlaywrightError):  # no driver or no browser build: skip
        return False


@unittest.skipUnless(browser_available(), "needs playwright, its Chromium and tools/engine_eval built")
class Browser(unittest.TestCase):
    def test_lists_block_requests_and_hide_elements_only_in_their_config(self):
        args = argparse.Namespace(timeout=15, settle=0.2, delay=0)

        async def go(origin):
            engine = await crawl.Engine.start(str(ENGINE), [str(LIST)])
            try:
                async with crawl.async_playwright() as playwright:
                    browser = await playwright.chromium.launch()
                    result = await crawl.crawl_site(
                        browser,
                        origin,
                        {"none": [], "listed": [str(LIST)]},
                        {"listed": engine},
                        [(["127.0.0.1"], ".banner")],
                        args,
                    )
                    await browser.close()
                    return result
            finally:
                await engine.close()

        with serving({"/ad.js": (200, "application/javascript", b"window.adLoaded = true;")}) as third:
            ad_url = f"http://127.0.0.1:{third.server_address[1]}/ad.js"
            page = (
                "<html><body><h1>Titulo</h1><p>Texto da materia.</p>"
                '<div class="banner" style="position:fixed;top:0;left:0;width:100%;height:100%">anuncio</div>'
                f'<script src="{ad_url}"></script>'
                '<a href="/politica/primeira-materia">um</a><a href="/esportes/segunda">dois</a></body></html>'
            ).encode()
            routes = {"/": (200, "text/html", page), "/politica/primeira-materia": (200, "text/html", page)}
            with serving(routes) as site:
                origin = f"http://127.0.0.1:{site.server_address[1]}"
                result = asyncio.run(go(origin))

        pages = {(p["config"], p["url"]): p for p in result["pages"]}
        home = f"{origin}/"
        self.assertEqual(
            [p["url"] for p in result["pages"]][:3],
            [home, f"{origin}/politica/primeira-materia", f"{origin}/esportes/segunda"],
        )
        self.assertEqual(len(result["pages"]), 6)

        plain, listed = pages[("none", home)], pages[("listed", home)]
        self.assertEqual([r["blocked"] for r in plain["requests"] if r["url"] == ad_url], [False])
        self.assertEqual([r["blocked"] for r in listed["requests"] if r["url"] == ad_url], [True])
        self.assertEqual(plain["metrics"]["matches"], {".banner": 1})
        self.assertEqual(listed["metrics"]["matches"], {".banner": 0})
        self.assertEqual((plain["metrics"]["overlays"], listed["metrics"]["overlays"]), (1, 0))
        self.assertGreaterEqual(listed["cosmetic_selectors"], 1)
        self.assertEqual(plain["metrics"]["overlay_details"], [{"selector": "div.banner", "text": "anuncio"}])
        self.assertEqual(listed["metrics"]["overlay_details"], [])

    def test_visible_ad_sized_boxes_with_a_marker_are_reported_as_slots(self):
        args = argparse.Namespace(timeout=15, settle=0.1, delay=0)

        async def go(url):
            async with crawl.async_playwright() as playwright:
                browser = await playwright.chromium.launch()
                record = await crawl.visit(browser, url, None, [], args)
                await browser.close()
                return record

        with serving({"/frame": (200, "text/html", b"<p>x</p>")}) as third:
            frame = f"http://127.0.0.1:{third.server_address[1]}/frame"
            page = (
                "<html><body>"
                '<div id="ad-slot-top" style="width:728px;height:90px"></div>'
                '<div class="card" style="width:300px;height:250px"></div>'
                '<div class="publicidade-box other" style="width:300px;height:250px">'
                f'<iframe src="{frame}" width="300" height="250"></iframe></div>'
                '<div id="ad-hidden" style="display:none;width:300px;height:250px"></div>'
                '<div id="ad-odd-size" style="width:301px;height:200px"></div>'
                '<div class="content-publication-data" style="width:320px;height:50px"></div>'
                "</body></html>"
            ).encode()
            with serving({"/": (200, "text/html", page)}) as site:
                record = asyncio.run(go(f"http://127.0.0.1:{site.server_address[1]}/"))

        self.assertEqual(
            record["metrics"]["slots"],
            [
                {"selector": "#ad-slot-top", "width": 728, "height": 90, "frame": None},
                {"selector": "div.publicidade-box.other", "width": 300, "height": 250, "frame": frame},
            ],
        )

    def test_a_page_that_cannot_load_is_recorded_not_raised(self):
        args = argparse.Namespace(timeout=5, settle=0, delay=0)

        async def go():
            async with crawl.async_playwright() as playwright:
                browser = await playwright.chromium.launch()
                record = await crawl.visit(browser, "http://127.0.0.1:1/", None, [], args)
                await browser.close()
                return record

        record = asyncio.run(go())
        self.assertIsNotNone(record["error"])
        self.assertNotIn("metrics", record)


if __name__ == "__main__":
    unittest.main()
