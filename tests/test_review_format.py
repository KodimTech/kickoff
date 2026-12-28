"""python3 -m unittest discover -s tests"""
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("breakdown_check_tests", ROOT / "tests/test_breakdown_check.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
FORMAT = ROOT / "skills/review/references/findings-format.md"
FIELDS = ("Affects", "Expected", "Observed", "Impact", "Correction", "Owner", "Closes when")
# IDs that already mean something else in a product.
TAKEN = {"H", "AC", "R", "F", "D", "E", "S", "M", "HYP", "EV", "EXP", "SEG"}


class ReviewFormatTest(unittest.TestCase):
    """The review documented in findings-format.md, saved in the backlog of test_breakdown_check.py."""

    maxDiff = None

    def setUp(self):
        self.case = base.BreakdownCheckTest()
        self.assertTrue(FORMAT.is_file(), "skills/review/references/findings-format.md does not exist")
        example = re.search(r"^```md\n(---\n.*?)^```", FORMAT.read_text(encoding="utf-8"), re.M | re.S)
        self.assertTrue(example, "findings-format.md has no ```md example that starts with the backlog header")
        self.header = base.check.front_matter(example.group(1))
        section = re.search(r"^## Review findings\n.*", example.group(1), re.M | re.S)
        self.assertTrue(section, "the example has no `## Review findings`")
        self.section = section.group(0)

    def reviewed(self, text, section):
        """`text` once the documented review is saved in it."""
        header = f"status: {self.header['status']}\nsource: D4\nopen_findings: {self.header['open_findings']}\n"
        self.assertIn("status: generated\nsource: D4\n", text)
        return text.replace("status: generated\nsource: D4\n", header) + "\n" + section

    def about(self, source):
        """The documented section, with its findings about `source`."""
        section, n = re.subn(r"\bH\d+ AC\d+\b", source, self.section)
        self.assertGreater(n, 0, "the example names no criterion")
        return section

    def test_a_saved_review_does_not_change_the_coverage(self):
        text = base.BACKLOG.replace("Covers: H2 AC3", "Covers: H2 AC1")
        expected = (["P4: met", "H1: S1", "H2: S2, S3", "Uncovered criteria: H2 AC3"], [])
        self.assertEqual(self.case.backlog(text=text), expected)
        # A finding also quotes the line that is wrong.
        for section in (self.section, self.about("H2 AC3"), self.about("H2 AC3\nCovers: H2 AC3\n")):
            with self.subTest(section):
                self.assertEqual(self.case.backlog(text=self.reviewed(text, section)), expected)

    def test_a_finding_does_not_re_approve_a_feature(self):
        # S4 is published for D8; D9 is approved and its pair is not in the line that retains the batch.
        text = (base.MIXED.replace("Covers: F3 / D9", "Tracker: LIN-150\nCovers: F3 / D8")
                + "\n## Published batches\n\n- Source: D8 · Decision: D6 · Items: S4 (LIN-150)\n")
        expected = (["P4: met, if every approved change of F3 / D8 has a story (S4)", "H1: S1", "H2: S2, S3", "F3 / D8: S4",
                     "Uncovered criteria: none"], [])
        self.assertEqual(self.case.backlog(text=text, **base.FEATURE), expected)
        self.assertEqual(self.case.backlog(text=self.reviewed(text, self.about("F3 / D8 → D9")), **base.FEATURE), expected)

    def test_documented_findings_are_complete_and_counted(self):
        self.assertEqual((self.header["status"], set(self.header)), ("reviewed", {"status", "source", "open_findings"}))
        parts = re.split(r"^### (.+)\n", self.section, flags=re.M)
        findings = dict(zip(parts[1::2], parts[2::2]))
        resolved = [title for title in findings if title.endswith("— resolved")]
        self.assertTrue(resolved, "the example has no resolved finding")
        self.assertEqual(int(self.header["open_findings"]), len(findings) - len(resolved))
        self.assertGreater(len(findings), len(resolved), "the example has no open finding")
        numbers = []
        for title, body in findings.items():
            with self.subTest(title):
                self.assertRegex(title, r"^[A-Z]+\d+\. \S")
                prefix, number = re.match(r"([A-Z]+)(\d+)", title).groups()
                self.assertNotIn(prefix, TAKEN)
                numbers.append(int(number))
                for field in FIELDS:
                    self.assertRegex(body, rf"(?m)^{field}: *\S")
                self.assertRegex(body, r"(?m)^Owner: (breakdown|define|mvp|feature)$")
        self.assertEqual(len(set(numbers)), len(parts[1::2]), "a finding ID is used twice")

    def test_rv2_quotes_what_s5_really_is(self):
        rv2 = re.search(r"^### RV2\. .*— resolved\n(.*?)(?=^### |\Z)", self.section, re.M | re.S)
        self.assertTrue(rv2, "the example has no resolved RV2")
        self.assertEqual(re.search(r"^Observed: (.*(?:\n(?![A-Z][a-z ]+:).+)*)", rv2.group(1), re.M).group(1).split(),
                         "S8 depends on S5, which creates the account.".split())
        self.assertEqual((self.header["open_findings"], re.search(r"^Owner: (\w+)$", rv2.group(1), re.M).group(1)), ("1", "breakdown"))


if __name__ == "__main__":
    unittest.main()
