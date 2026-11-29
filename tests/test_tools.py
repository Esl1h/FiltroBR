"""Tests for tools/upstream.py, tools/dedupe.py and tools/scriptlets_check.py. Run from the repo root:
python3 -m unittest discover -s tests -p 'test_*.py'
"""

import contextlib
import http.server
import io
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from typing import ClassVar

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import dedupe
import scriptlets_check
import upstream


class Normalize(unittest.TestCase):
    def test_skips_comments_headers_and_blanks(self):
        for line in ("", "   ", "! comment", "[Adblock Plus 2.0]"):
            self.assertIsNone(dedupe.normalize(line))

    def test_cosmetic_domain_order_and_case(self):
        self.assertEqual(dedupe.normalize(" B.com,a.com##.Banner "), dedupe.normalize("a.com,b.com##.Banner"))

    def test_cosmetic_selector_keeps_case(self):
        self.assertNotEqual(dedupe.normalize("a.com##.Banner"), dedupe.normalize("a.com##.banner"))

    def test_network_option_order(self):
        self.assertEqual(
            dedupe.normalize("||x.com^$script,third-party"), dedupe.normalize("||x.com^$third-party,script")
        )

    def test_network_rule_without_options_is_unchanged(self):
        self.assertEqual(dedupe.normalize("||x.com^"), "||x.com^")

    def test_cosmetic_exception_differs_from_hide(self):
        self.assertNotEqual(dedupe.normalize("a.com#@#.x"), dedupe.normalize("a.com##.x"))


class Dedupe(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        (self.tmp / "src" / "ads").mkdir(parents=True)
        (self.tmp / "up").mkdir()
        (self.tmp / "src" / "ads" / "site.txt").write_text(
            "! === site ===\nb.com,a.com##.old\nc.com##.fresh\n||own.example^\n", encoding="utf-8"
        )
        (self.tmp / "up" / "easylist.txt").write_text(
            "! Title: EasyList\na.com,b.com##.old\nc.com##.fresh\n", encoding="utf-8"
        )

    def run_dedupe(self, *extra):
        args = ["--src", str(self.tmp / "src"), "--upstream-dir", str(self.tmp / "up"), *extra]
        with contextlib.redirect_stdout(io.StringIO()):
            return dedupe.main(args)

    def test_old_duplicates_are_reported_but_pass(self):
        self.assertEqual(self.run_dedupe(), 0)

    def test_new_duplicate_fails(self):
        new = self.tmp / "new.txt"
        new.write_text("c.com##.fresh\n", encoding="utf-8")
        self.assertEqual(self.run_dedupe("--new-rules", str(new)), 1)

    def test_new_rule_not_upstream_passes(self):
        new = self.tmp / "new.txt"
        new.write_text("||own.example^\n", encoding="utf-8")
        self.assertEqual(self.run_dedupe("--new-rules", str(new)), 0)


WIKI = """## General purpose scriptlets
### set-cookie.js [link](https://example.com)
### abort-current-script.js [link](https://example.com)
### acs.js /
### ~remove-class.js~ [link](https://example.com)
### trusted-set-cookie.js [link](https://example.com)
"""


class Scriptlets(unittest.TestCase):
    def test_registry_reads_names_aliases_and_deprecated(self):
        names, deprecated = scriptlets_check.registry(WIKI)
        self.assertEqual(
            names, {"set-cookie", "abort-current-script", "acs", "remove-class", "trusted-set-cookie"}
        )
        self.assertEqual(deprecated, {"remove-class"})

    def test_check_classifies_rules(self):
        names, deprecated = scriptlets_check.registry(WIKI)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a.txt").write_text(
                "x.com##+js(set-cookie, a, 1)\n"
                "x.com##+js(acs, foo)\n"
                "x.com##+js(remove-class, a, body)\n"
                "x.com##+js(trusted-set-cookie, a, 1)\n"
                "x.com##+js(set-cokie, a, 1)\n"
                "x.com##.not-a-scriptlet\n",
                encoding="utf-8",
            )
            errors, warnings = scriptlets_check.check(Path(tmp), names, deprecated)
        self.assertEqual(len(errors), 2)
        self.assertIn("trusted scriptlet 'trusted-set-cookie'", errors[0])
        self.assertIn("unknown scriptlet 'set-cokie'", errors[1])
        self.assertEqual(len(warnings), 1)
        self.assertIn("'remove-class' is deprecated", warnings[0])


class Handler(http.server.BaseHTTPRequestHandler):
    hits: ClassVar[list[str | None]] = []

    def do_GET(self):
        Handler.hits.append(self.headers.get("If-None-Match"))
        if self.headers.get("If-None-Match") == '"v1"':
            self.send_response(304)
            self.end_headers()
            return
        body = b"! list\n||a.example^\n"
        self.send_response(200)
        self.send_header("ETag", '"v1"')
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Fetch(unittest.TestCase):
    def test_second_fetch_revalidates_and_reuses_the_cache(self):
        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/list.txt"
        Handler.hits.clear()
        with tempfile.TemporaryDirectory() as cache:
            first = upstream.fetch(url, Path(cache))
            second = upstream.fetch(url, Path(cache))
        self.assertEqual(first, second)
        self.assertEqual(Handler.hits, [None, '"v1"'])


if __name__ == "__main__":
    unittest.main()
