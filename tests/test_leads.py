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
                "ads.example.com": {"blocked"},
                "site.com.br": {"site"},
                "tracker.example.net": {"blocked"},
                "site2.com.br": {"site"},
                "site3.com.br": {"site"},
            },
        )

    def test_a_host_can_be_both(self):
        found = leads.hosts_in("||cdn.example.com^\ncdn.example.com##.ad\n")
        self.assertEqual(found, {"cdn.example.com": {"blocked", "site"}})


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


class Exists(unittest.TestCase):
    def test_a_label_the_resolver_cannot_encode_is_gone(self):
        self.assertFalse(leads.exists("a" * 70 + ".com", tries=1))

    def test_localhost_resolves(self):
        self.assertTrue(leads.exists("localhost", tries=1))


if __name__ == "__main__":
    unittest.main()
