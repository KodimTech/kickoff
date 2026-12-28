"""python3 -m unittest discover -s tests"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("audit", ROOT / "evals/audit.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class SavesTest(unittest.TestCase):
    def test_a_plain_redirect_counts_only_when_its_variable_holds_a_kickoff_path(self):
        for part, saved in ((' .; cat a > "$f"', True), (" .; cat a >> ${f}", True), (' . > "$out"', False), (' .; cat "$f"', False)):
            with self.subTest(part):
                self.assertEqual(audit.saves("f=.kickoff/a.md; out=/tmp/o; check.py" + part, part), saved)
