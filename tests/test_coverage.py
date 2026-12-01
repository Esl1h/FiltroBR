"""Tests for tools/crawl/coverage.py. Run from the repo root:
python3 -m unittest discover -s tests -p 'test_*.py'
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "crawl"))

import coverage

ENGINE = ROOT / "tools" / "engine_eval" / "target" / "release" / "engine_eval"
ENGINE_LIST = ROOT / "tests" / "fixtures" / "engine-list.txt"

AD = "https://ads.test/a.js"


def is_ad(url: str, source: str, kind: str) -> bool:
    return "ads.test" in url


def page(url, config, blocked=False, text=1000, overlays=0, locked=False, errors=0, matches=None):
    return {
        "url": url,
        "config": config,
        "error": None,
        "requests": [{"url": AD, "type": "script", "blocked": blocked}],
        "metrics": {
            "text": text,
            "overlays": overlays,
            "scroll_locked": locked,
            "console_errors": errors,
            "matches": matches or {},
        },
    }


def sample() -> list[dict]:
    a = "https://site.test/"
    failed = {"url": "https://site.test/b", "config": "recommended", "error": "timeout", "requests": []}
    return [
        {
            "origin": "https://site.test",
            "skipped": None,
            "pages": [
                page(a, "none", overlays=1, matches={".gone": 0, ".left": 2, "bad[": -1}),
                page(a, "recommended", blocked=True, matches={".left": 2}),
                page(a, "filtrobr", blocked=True, text=700, locked=True, errors=1, matches={".left": 0}),
                failed,
            ],
        },
        {"origin": "https://robots.test", "skipped": "robots.txt", "pages": []},
    ]


class Summarize(unittest.TestCase):
    def setUp(self):
        self.summary = coverage.summarize(sample(), is_ad)

    def test_counts_per_configuration(self):
        none, base = self.summary["configs"]["none"], self.summary["configs"]["recommended"]
        self.assertEqual((none["pages"], none["clean_of_ads"], none["no_overlay"]), (1, 0, 0))
        self.assertEqual((base["pages"], base["clean_of_ads"], base["failed"]), (1, 1, 1))

    def test_gain_counts_elements_the_recommended_lists_leave_visible(self):
        self.assertEqual(self.summary["gain"], {"pages": 1, "pages_with_elements": 1, "elements": 2})

    def test_flags_each_kind_of_breakage_once(self):
        reasons = sorted(b["reason"] for b in self.summary["breakage"])
        self.assertEqual(
            reasons,
            [
                "erros de console novos com o FiltroBR",
                "scroll travado só com o FiltroBR",
                "texto principal caiu mais de 20%",
            ],
        )

    def test_selector_buckets_come_from_the_unlisted_configuration(self):
        self.assertEqual(self.summary["dead_selectors"], [".gone"])
        self.assertEqual(self.summary["invalid_selectors"], ["bad["])
        self.assertEqual(self.summary["skipped_by_robots"], ["https://robots.test"])

    def test_an_http_error_page_counts_as_a_failure_not_a_measurement(self):
        blocked = dict(page("https://site.test/", "none"), status=403)
        summary = coverage.summarize(
            [{"origin": "https://site.test", "skipped": None, "pages": [blocked]}], is_ad
        )
        self.assertEqual(summary["configs"]["none"], {"failed": 1})

    def test_a_clean_run_reports_no_breakage(self):
        clean = [
            {
                "origin": "https://site.test",
                "skipped": None,
                "pages": [
                    page("https://site.test/", c, blocked=c != "none")
                    for c in ("none", "recommended", "filtrobr")
                ],
            }
        ]
        self.assertEqual(coverage.summarize(clean, is_ad)["breakage"], [])


class Render(unittest.TestCase):
    def test_report_shows_percentages_breakage_and_limits(self):
        text = coverage.render(coverage.summarize(sample(), is_ad))
        self.assertTrue(text.endswith("\n") and not text.endswith("\n\n"))
        for fragment in (
            "### recommended",
            "- Sem requisições a anúncios conhecidos: 100.0%",
            "- Sem requisições a anúncios conhecidos: 0.0%",
            "- Requisições a anúncios conhecidos por página, em média: 1.0",
            "- Requisições a anúncios conhecidos por página, em média: 0.0",
            "- https://site.test/: scroll travado só com o FiltroBR",
            "- `.gone`",
            "subestima o que um navegador real bloqueia",
            "- robots.test",
        ):
            self.assertIn(fragment, text)

    def test_percent_without_pages_says_so(self):
        self.assertEqual(coverage.percent(0, 0), "sem dados")


class Main(unittest.TestCase):
    def test_exits_2_when_there_are_no_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            argv = ["coverage.py", f"--crawl={tmp}", "--reference", "x.txt", f"--out={tmp}/out.md"]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(coverage.main(), 2)

    def test_exits_2_when_the_engine_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a.json").write_text(json.dumps(sample()[1]))
            argv = [
                "coverage.py",
                f"--crawl={tmp}",
                "--reference",
                "x.txt",
                f"--engine={tmp}/nope",
                f"--out={tmp}/o.md",
            ]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(coverage.main(), 2)


@unittest.skipUnless(ENGINE.exists(), "needs tools/engine_eval built")
class ReferenceEngine(unittest.TestCase):
    def test_answers_from_the_lists_and_caches(self):
        reference = coverage.Reference(str(ENGINE), [str(ENGINE_LIST)])
        try:
            self.assertTrue(reference.is_ad("https://ads.example/x.js", "https://example.com/", "script"))
            self.assertFalse(reference.is_ad("https://ads.example/ok/y.js", "https://example.com/", "script"))
            self.assertFalse(reference.is_ad("https://other.example/", "https://example.com/", "script"))
            self.assertEqual(len(reference.cache), 3)
            self.assertTrue(reference.is_ad("https://ads.example/x.js", "https://example.com/", "script"))
            self.assertEqual(len(reference.cache), 3)
        finally:
            reference.close()


if __name__ == "__main__":
    unittest.main()
