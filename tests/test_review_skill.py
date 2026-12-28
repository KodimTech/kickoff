"""python3 -m unittest discover -s tests"""
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("breakdown_skill_tests", ROOT / "tests/test_breakdown_skill.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


class ReviewSkillTest(base.SkillChecks, unittest.TestCase):
    name, scenarios = "review", range(1, 17)
    fields = ("Context", "Findings", "Writes", "P4", "P5", "Status", "Next", "Prohibited")

    def test_run_routes_to_an_installed_skill(self):
        routing, states = ((ROOT / f"skills/run/references/{name}.md").read_text(encoding="utf-8")
                           for name in ("routing", "workflow-states"))
        for source, text, row in (("intent", routing, r"^\| `review-backlog` \|[^|]*\| `(\w+)` \|$"),
                                  ("registry", routing, r"^\| Review \| `(\w+)` \| Automatic \|"),
                                  ("state", states, r"^\| `BACKLOG_GENERATED` \| P4 \| P5 \| `(\w+)` \|")):
            with self.subTest(source):
                found = re.search(row, text, re.M)
                self.assertTrue(found, f"no {source} row for the review")
                self.assertTrue((ROOT / f"skills/{found.group(1)}/SKILL.md").is_file(),
                                f"run routes to {found.group(1)}, which is not installed")


if __name__ == "__main__":
    unittest.main()
