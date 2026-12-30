"""python3 -m unittest discover -s tests"""
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("breakdown_skill_tests", ROOT / "tests/test_breakdown_skill.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


class PublishSkillTest(base.SkillChecks, unittest.TestCase):
    name, scenarios = "publish", range(1, 21)
    fields = ("Context", "Tracker", "Writes", "Local", "P7", "Status", "Next", "Prohibited")

    def test_run_routes_to_an_installed_skill(self):
        routing, states = ((ROOT / f"skills/run/references/{name}.md").read_text(encoding="utf-8")
                           for name in ("routing", "workflow-states"))
        for source, text, row in (("intent", routing, r"^\| `publish-backlog` \|[^|]*\| `(\w+)` \|$"),
                                  ("registry", routing, r"^\| Publish \| `(\w+)` \| Automatic"),
                                  ("state", states, r"^\| `BACKLOG_APPROVED` \| P6 \| P7 \| `(\w+)` \|")):
            with self.subTest(source):
                found = re.search(row, text, re.M)
                self.assertTrue(found, f"no {source} row for the publication")
                self.assertTrue((ROOT / f"skills/{found.group(1)}/SKILL.md").is_file(),
                                f"run routes to {found.group(1)}, which is not installed")

    def test_scenarios_count_their_writes_and_claim_no_run(self):
        self.assertTrue(self.evals.is_file(), "evals/publish-scenarios.md does not exist")
        text = self.evals.read_text(encoding="utf-8")
        writes = re.findall(r"^- \*\*Writes:\*\*(.*(?:\n  .*)*)", text, re.M)
        self.assertGreaterEqual(len(writes), 20)
        for line in writes:
            self.assertRegex(line, r"\d", "a scenario does not say how many tracker writes it expects")
        executed = re.search(r"^## Executed checks\n(.*)", text, re.M | re.S)
        self.assertTrue(executed, "no `## Executed checks`")
        rows = re.findall(r"^\|.*\|$", executed.group(1), re.M)
        self.assertEqual(len(rows), 2, "the table of model runs must have its header and no result")


if __name__ == "__main__":
    unittest.main()
