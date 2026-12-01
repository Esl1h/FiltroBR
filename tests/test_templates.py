"""Checks that every issue form asks for what the plan requires. Run from the repo root:
python3 -m unittest discover -s tests -p 'test_*.py'
"""

import re
import unittest
from pathlib import Path

FORMS = Path(__file__).resolve().parent.parent / ".github" / "ISSUE_TEMPLATE"
NAMES = ("anuncio-nao-bloqueado", "falso-positivo", "paywall", "novo-site")
REQUIRED = {"url", "cliente", "versao", "listas", "print", "passos"}


def fields(text: str) -> dict[str, bool]:
    """Field id -> required, read from the '  - type:' blocks of a GitHub issue form."""
    found = {}
    for block in re.split(r"(?m)^  - type: ", text)[1:]:
        match = re.search(r"(?m)^    id: (\S+)$", block)
        if match:
            found[match.group(1)] = "required: true" in block
    return found


class IssueForms(unittest.TestCase):
    def test_each_form_has_the_header_a_label_and_the_required_fields(self):
        for name in NAMES:
            text = (FORMS / f"{name}.yml").read_text(encoding="utf-8")
            for key in ("name:", "description:", "title:", "labels:", "body:"):
                self.assertRegex(text, rf"(?m)^{key}", f"{name}: missing {key}")
            self.assertRegex(text, r'(?m)^labels: \["[a-z-]+"\]$', f"{name}: needs a label")
            found = fields(text)
            self.assertLessEqual(REQUIRED, found.keys(), f"{name}: missing fields")
            for field in REQUIRED:
                self.assertTrue(found[field], f"{name}: {field} must be required")

    def test_field_ids_are_unique_within_a_form(self):
        for name in NAMES:
            ids = re.findall(r"(?m)^    id: (\S+)$", (FORMS / f"{name}.yml").read_text(encoding="utf-8"))
            self.assertEqual(len(ids), len(set(ids)), name)

    def test_blank_issues_are_off_and_every_form_is_covered(self):
        self.assertIn("blank_issues_enabled: false", (FORMS / "config.yml").read_text(encoding="utf-8"))
        self.assertEqual(sorted(p.stem for p in FORMS.glob("*.yml") if p.stem != "config"), sorted(NAMES))


if __name__ == "__main__":
    unittest.main()
