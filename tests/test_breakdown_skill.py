"""python3 -m unittest discover -s tests"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def prose(path):
    """The text outside code fences, whose paths belong to an example product."""
    return re.sub(r"^ *```.*?^ *```", "", path.read_text(encoding="utf-8"), flags=re.M | re.S)


def sections(path):
    """{heading: its text, up to the next heading}"""
    parts = re.split(r"^#+ (.+?)\s*$", prose(path), flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


class TextChecks:
    """A skill's text and its scenarios. Each skill's test sets `name`, `scenarios` (their numbers) and `fields`."""

    def setUp(self):
        self.skill = ROOT / f"skills/{self.name}/SKILL.md"
        self.evals = ROOT / f"evals/{self.name}-scenarios.md"

    def test_scenarios_are_complete(self):
        self.assertTrue(self.evals.is_file(), f"evals/{self.name}-scenarios.md does not exist")
        parts = re.split(r"^## (?:(\d+)\. )?", self.evals.read_text(encoding="utf-8"), flags=re.M)
        cases = {int(n): body for n, body in zip(parts[1::2], parts[2::2]) if n}
        self.assertEqual(sorted(set(self.scenarios) - set(cases)), [], "missing scenarios")
        for n, body in cases.items():
            for field in self.fields:
                self.assertRegex(body, rf"(?m)^- \*\*{field}:\*\*\s+(?!- \*\*)\S", f"scenario {n} has no {field}")

    def test_references_resolve(self):
        self.assertTrue(self.skill.is_file(), f"skills/{self.name}/SKILL.md is not installed")
        headings = {}
        for p in ROOT.rglob("*.md"):
            found = re.findall(r"^#+ (.+?)\s*$", p.read_text(encoding="utf-8"), re.M)
            headings.setdefault(p.name, set()).update(found)
        for path in [*self.skill.parent.rglob("*.md"), self.evals]:
            text = prose(path)
            for code in re.findall(r"`([^`]+)`", text):
                code = " ".join(code.split())
                target, _, section = code.partition(" § ")
                # Any other path (../review/SKILL.md, ../product/prd.md) may be absent here by design.
                if target.startswith("../") and "/references/" in target or path == self.skill and target.startswith("references/"):
                    self.assertTrue((path.parent / target).is_file(), f"{path.name}: {target} does not exist")
                if section and Path(target).name in headings:
                    self.assertTrue(any(h == section or h.startswith(section + " (") for h in headings[Path(target).name]),
                                    f"{path.name}: no section {code}")
            for link in re.findall(r"\]\(([^)#:]+)(?:#[^)]*)?\)", re.sub(r"`[^`]+`", "", text)):
                self.assertTrue((path.parent / link).exists(), f"{path.name}: broken link {link}")

    def test_cited_steps_exist(self):
        """`<file>.md § Section`, step 4 · § Section, step 4 · step 4 of § Section: that section has a step 4."""
        for path in [*self.skill.parent.rglob("*.md"), self.evals]:
            text = " ".join(prose(path).split())
            own = self.skill if path == self.evals else path
            cited = [(target, section, step) for target, section, step in
                     re.findall(r"`([^`]+\.md) § ([^`]+)`,? step (\d+)", text)]
            cited += [("", section, step) for section, step in re.findall(r"(?<!\.md )§ ([A-Z][\w ]*?),? step (\d+)", text)]
            cited += [("", section, step) for step, section in re.findall(r"step (\d+) of § ([A-Z]\w*)", text)]
            for target, section, step in cited:
                files = [own] if not target else [p for p in (path.parent / target, *ROOT.rglob(Path(target).name)) if p.is_file()][:1]
                self.assertTrue(files, f"{path.name}: {target} does not exist")
                body = sections(files[0]).get(section)
                self.assertIsNotNone(body, f"{path.name}: {files[0].name} has no section {section}")
                self.assertRegex(body, rf"(?m)^{step}\. ", f"{path.name}: {files[0].name} § {section} has no step {step}")


class SkillChecks(TextChecks):
    """A skill that is also announced in both runtimes."""

    def test_shipped_in_both_runtimes(self):
        self.assertTrue(self.skill.is_file(), f"skills/{self.name}/SKILL.md is not installed")
        metadata = self.skill.read_text(encoding="utf-8").split("---", 2)[1]
        self.assertRegex(metadata, rf"(?m)^name: {self.name}$")
        self.assertRegex(metadata, r"(?m)^description: ['\"]?Use ")
        self.assertRegex(metadata, r"(?m)^  writes_product_code: false$")

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        shipped = set(re.findall(r"^\| `(\w+)` \|.*\| Shipped", readme, re.M))
        self.assertEqual(shipped, {p.parent.name for p in ROOT.glob("skills/*/SKILL.md")})
        version, ships = re.search(r"\*\*Status: (\S+) ships (.*?)\*\*", readme, re.S).groups()
        self.assertIn(f"`{self.name}`", ships)
        self.assertNotRegex(readme, rf"(?i)`{self.name}`[^.|]*\bplanned")

        claude, codex = (json.loads((ROOT / d / "plugin.json").read_text(encoding="utf-8"))
                         for d in (".claude-plugin", ".codex-plugin"))
        self.assertRegex(codex["interface"]["longDescription"], rf"\b{self.name}\b")
        self.assertEqual((claude["version"], codex["version"]), (version, version))


class BreakdownSkillTest(SkillChecks, unittest.TestCase):
    name, scenarios = "breakdown", range(1, 16)
    fields = ("Context", "Stories", "Writes", "P4", "Status", "Next", "Prohibited")


if __name__ == "__main__":
    unittest.main()
