"""Tests for tools/leads.py. Run from the repo root:
python3 -m unittest discover -s tests -p 'test_*.py'
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import leads

LIST = """[Adblock Plus 2.0]
! ||commented.example.com^
||ads.example.com^$third-party,domain=Site.com.br|~skip.com.br
||Tracker.example.net/path/pixel.gif
||whole.example.net^$third-party,~image,script
||strip.example.net^$removeparam=utm
@@||allowed.example.org^
site2.com.br,~off.com.br##.banner
site3.com.br#?#div:has(.ad)
site4.com.br#@#.banner
##.generic
||wild*.example.org^
||localhost^
"""


class HostsIn(unittest.TestCase):
    def test_reads_blocked_hosts_and_sites_and_drops_the_rest(self):
        self.assertEqual(
            leads.hosts_in(LIST),
            {
                "ads.example.com": {"partial"},
                "site.com.br": {"site"},
                "tracker.example.net": {"partial"},
                "whole.example.net": {"blocked"},
                "strip.example.net": {"partial"},
                "site2.com.br": {"site"},
                "site3.com.br": {"site"},
            },
        )

    def test_a_host_can_be_both(self):
        found = leads.hosts_in("||cdn.example.com^\ncdn.example.com##.ad\n")
        self.assertEqual(found, {"cdn.example.com": {"blocked", "site"}})

    def test_only_a_plain_whole_host_rule_is_blocked(self):
        for rest, kind in (
            ("^", "blocked"),
            ("^|", "blocked"),
            ("^$third-party", "blocked"),
            ("", "partial"),
            ("/ads/", "partial"),
            ("^$domain=a.com", "partial"),
            ("^$csp=x", "partial"),
        ):
            self.assertEqual(leads.kind_of(rest), kind, rest)


class Classify(unittest.TestCase):
    protected = ("gov.br", "itau.com.br")

    def status(self, host, kinds=frozenset({"blocked"}), resolves=True, covered=False):
        def no_dns(_):
            raise AssertionError("must not be asked")

        return leads.classify(
            host,
            set(kinds),
            list(self.protected),
            (lambda _: resolves) if resolves is not None else no_dns,
            (lambda _: covered) if covered is not None else no_dns,
        )

    def test_protected_wins_and_covers_subdomains_only_at_a_label_boundary(self):
        self.assertEqual(self.status("ads.itau.com.br", resolves=None, covered=None), "protected")
        self.assertEqual(self.status("itau.com.br", resolves=None, covered=None), "protected")
        self.assertEqual(self.status("notitau.com.br"), "lead")

    def test_gone_is_decided_before_covered(self):
        self.assertEqual(self.status("dead.example.com", resolves=False, covered=None), "gone")

    def test_covered_only_for_blocked_hosts(self):
        self.assertEqual(self.status("ads.example.com", covered=True), "covered")
        self.assertEqual(self.status("news.com.br", kinds={"site"}, covered=None), "lead")

    def test_a_live_uncovered_host_is_a_lead(self):
        self.assertEqual(self.status("ads.example.com"), "lead")


class SeenIn(unittest.TestCase):
    @staticmethod
    def page(url, *requests, status=200):
        return {
            "url": url,
            "status": status,
            "error": None,
            "requests": [{"url": u, "type": "script"} for u in requests],
        }

    def test_counts_third_party_sites_and_unblocked_requests(self):
        results = [
            {
                "pages": [
                    self.page("https://a.com.br/", "https://cdn.ads.net/x.js", "https://cdn.ads.net/y.js")
                ]
            },
            {"pages": [self.page("https://b.com.br/", "https://ads.net/z.js", "https://other.net/z.js")]},
            {"pages": [self.page("https://ads.net/", "https://ads.net/own.js")]},  # first party
            {"pages": [self.page("https://c.com.br/", "https://ads.net/e.js", status=403)]},
        ]
        found = leads.seen_in(results, {"ads.net"}, lambda url, page, kind: url.endswith("x.js"))
        self.assertEqual(found, {"ads.net": {"sites": {"a.com.br", "b.com.br"}, "open": 2}})

    def test_a_host_nobody_requested_is_absent(self):
        self.assertEqual(
            leads.seen_in([{"pages": [self.page("https://a.com.br/")]}], {"ads.net"}, lambda *_: False), {}
        )


class Exists(unittest.TestCase):
    def test_a_label_the_resolver_cannot_encode_is_gone(self):
        self.assertFalse(leads.exists("a" * 70 + ".com", tries=1))

    def test_localhost_resolves(self):
        self.assertTrue(leads.exists("localhost", tries=1))


if __name__ == "__main__":
    unittest.main()
