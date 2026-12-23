"""python3 -m unittest discover -s tests"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/breakdown/SKILL.md"
SCENARIOS = ROOT / "evals/breakdown-scenarios.md"
FIELDS = ("Context", "Stories", "Writes", "P4", "Status", "Next", "Prohibited")


def prose(path):
    """The text outside code fences, whose paths belong to an example product."""
    return re.sub(r"^ *```.*?^ *```", "", path.read_text(encoding="utf-8"), flags=re.M | re.S)


class BreakdownSkillTest(unittest.TestCase):
    def test_shipped_in_both_runtimes(self):
        self.assertTrue(SKILL.is_file(), "skills/breakdown/SKILL.md is not installed")
        metadata = SKILL.read_text(encoding="utf-8").split("---", 2)[1]
        self.assertRegex(metadata, r"(?m)^name: breakdown$")
        self.assertRegex(metadata, r"(?m)^description: ['\"]?Use ")
        self.assertRegex(metadata, r"(?m)^  writes_product_code: false$")

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        shipped = set(re.findall(r"^\| `(\w+)` \|.*\| Shipped", readme, re.M))
        self.assertEqual(shipped, {p.parent.name for p in ROOT.glob("skills/*/SKILL.md")})
        version, ships = re.search(r"\*\*Status: (\S+) ships (.*?)\*\*", readme, re.S).groups()
        self.assertIn("`breakdown`", ships)

        claude, codex = (json.loads((ROOT / d / "plugin.json").read_text(encoding="utf-8"))
                         for d in (".claude-plugin", ".codex-plugin"))
        self.assertRegex(codex["interface"]["longDescription"], r"\bbreakdown\b")
        self.assertEqual((claude["version"], codex["version"]), (version, version))

    def test_scenarios_are_complete(self):
        self.assertTrue(SCENARIOS.is_file(), "evals/breakdown-scenarios.md does not exist")
        parts = re.split(r"^## (?:(\d+)\. )?", SCENARIOS.read_text(encoding="utf-8"), flags=re.M)
        cases = {int(n): body for n, body in zip(parts[1::2], parts[2::2]) if n}
        self.assertEqual(sorted(set(range(1, 15)) - set(cases)), [], "missing scenarios")
        for n, body in cases.items():
            for field in FIELDS:
                self.assertRegex(body, rf"(?m)^- \*\*{field}:\*\*\s+(?!- \*\*)\S", f"scenario {n} has no {field}")

    def test_references_resolve(self):
        self.assertTrue(SKILL.is_file(), "skills/breakdown/SKILL.md is not installed")
        headings = {}
        for p in ROOT.rglob("*.md"):
            found = re.findall(r"^#+ (.+?)\s*$", p.read_text(encoding="utf-8"), re.M)
            headings.setdefault(p.name, set()).update(found)
        for path in [*SKILL.parent.rglob("*.md"), SCENARIOS]:
            text = prose(path)
            for code in re.findall(r"`([^`]+)`", text):
                code = " ".join(code.split())
                target, _, section = code.partition(" § ")
                # Any other path (../review/SKILL.md, ../product/prd.md) may be absent here by design.
                if target.startswith("../") and "/references/" in target:
                    self.assertTrue((path.parent / target).is_file(), f"{path.name}: {target} does not exist")
                if section and Path(target).name in headings:
                    self.assertTrue(any(h == section or h.startswith(section + " (") for h in headings[Path(target).name]),
                                    f"{path.name}: no section {code}")
            for link in re.findall(r"\]\(([^)#:]+)(?:#[^)]*)?\)", re.sub(r"`[^`]+`", "", text)):
                self.assertTrue((path.parent / link).exists(), f"{path.name}: broken link {link}")


if __name__ == "__main__":
    unittest.main()
