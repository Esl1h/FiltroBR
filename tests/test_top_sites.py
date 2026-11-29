"""Tests for tools/coverage/top_sites.py. Run from the repo root:
python3 -m unittest discover -s tests -p 'test_*.py'
"""

import contextlib
import gzip
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "coverage"))

import top_sites

SAMPLE = ROOT / "tests" / "fixtures" / "crux-sample.csv"
BRANDS = ["globo.com", "r7.com", "tecnoblog.net"]


class Select(unittest.TestCase):
    def test_keeps_br_and_brand_origins_sorted_by_bucket_then_origin(self):
        rows = top_sites.select(SAMPLE.read_text(), BRANDS, 50000)
        self.assertEqual(
            rows,
            [
                ("https://g1.globo.com", 1000, "noticias"),
                ("https://sso.acesso.gov.br", 1000, "governo"),
                ("https://www.globo.com", 1000, "outros"),
                ("https://www.itau.com.br", 1000, "bancos"),
                ("http://r7.com", 5000, "noticias"),
                ("https://www.defensoria.sp.def.br", 5000, "governo"),
                ("https://tecnoblog.net", 10000, "tecnologia"),
                ("https://www.folha.uol.com.br", 10000, "noticias"),
            ],
        )

    def test_a_lower_bucket_limit_drops_the_rest(self):
        rows = top_sites.select(SAMPLE.read_text(), BRANDS, 1000)
        self.assertEqual({bucket for _, bucket, _ in rows}, {1000})

    def test_unexpected_header_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "origin,rank"):
            top_sites.select("site,position\nhttps://a.com.br,1000\n", [], 50000)

    def test_a_list_with_nothing_brazilian_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "format may have changed"):
            top_sites.select("origin,rank\nhttps://a.com,1000\n", [], 50000)


class Suggestions(unittest.TestCase):
    def test_lists_uncovered_banks_and_government_suffixes_only(self):
        rows = top_sites.select(SAMPLE.read_text(), BRANDS, 50000)
        self.assertEqual(top_sites.suggestions(rows, ["gov.br"]), ["def.br", "itau.com.br"])

    def test_a_subdomain_is_dropped_when_its_parent_is_suggested(self):
        rows = [
            ("https://www.bb.com.br", 1000, "bancos"),
            ("https://www2.bb.com.br", 1000, "bancos"),
            ("https://autoatendimento.bb.com.br", 5000, "bancos"),
            ("https://c6bank.com.br", 1000, "bancos"),
        ]
        self.assertEqual(top_sites.suggestions(rows, []), ["bb.com.br", "c6bank.com.br"])

    def test_nothing_is_suggested_once_covered(self):
        rows = top_sites.select(SAMPLE.read_text(), BRANDS, 50000)
        self.assertEqual(top_sites.suggestions(rows, ["gov.br", "def.br", "itau.com.br"]), [])


class Load(unittest.TestCase):
    def test_reads_gzip_and_plain_files_alike(self):
        with tempfile.TemporaryDirectory() as tmp:
            packed = Path(tmp) / "list.csv.gz"
            packed.write_bytes(gzip.compress(SAMPLE.read_bytes()))
            self.assertEqual(top_sites.load(str(packed)), top_sites.load(str(SAMPLE)))

    def test_refuses_a_stream_that_unpacks_too_large(self):
        with tempfile.TemporaryDirectory() as tmp:
            packed = Path(tmp) / "bomb.csv.gz"
            packed.write_bytes(gzip.compress(b"x" * 1000))
            with (
                mock.patch.object(top_sites, "MAX_BYTES", 100),
                self.assertRaisesRegex(ValueError, "once unpacked"),
            ):
                top_sites.load(str(packed))


class Main(unittest.TestCase):
    def run_main(self, tmp: Path) -> tuple[int, str]:
        brands = tmp / "brands.txt"
        brands.write_text("# comment\nglobo.com\nr7.com\ntecnoblog.net\n")
        protected = tmp / "protected.txt"
        protected.write_text("! header\ngov.br\n")
        argv = [
            "top_sites.py",
            f"--source={SAMPLE}",
            f"--brands={brands}",
            f"--protected={protected}",
            f"--out={tmp / 'top.csv'}",
            f"--suggestions={tmp / 'sug.txt'}",
        ]
        stdout = io.StringIO()
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(stdout):
            return top_sites.main(), stdout.getvalue()

    def test_writes_csv_and_suggestions_and_reruns_identically(self):
        with tempfile.TemporaryDirectory() as tmp_name:
            tmp = Path(tmp_name)
            status, out = self.run_main(tmp)
            self.assertEqual(status, 0)
            self.assertIn("8 origins", out)
            first = (tmp / "top.csv").read_text(), (tmp / "sug.txt").read_text()
            self.assertTrue(
                first[0].startswith("origin,rank_bucket,categoria\nhttps://g1.globo.com,1000,noticias\n")
            )
            self.assertTrue(first[1].endswith("\ndef.br\nitau.com.br\n"))
            self.run_main(tmp)
            self.assertEqual(first, ((tmp / "top.csv").read_text(), (tmp / "sug.txt").read_text()))

    def test_a_missing_source_exits_2_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp_name:
            tmp = Path(tmp_name)
            (tmp / "brands.txt").write_text("")
            argv = ["top_sites.py", f"--source={tmp / 'nope.csv'}", f"--brands={tmp / 'brands.txt'}"]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(top_sites.main(), 2)


if __name__ == "__main__":
    unittest.main()
