"""python3 -m unittest discover -s tests"""
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(f"{name}_base", ROOT / f"tests/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


texts, breakdown, discovery = load("test_breakdown_skill"), load("test_breakdown_check"), load("test_discovery_check")
SHARED = ROOT / "references/knowledge-base.md"


class RunTextTest(texts.TextChecks, unittest.TestCase):
    name, scenarios, fields = "run", range(1, 23), ("Context",)


class DiscoveryTextTest(texts.TextChecks, unittest.TestCase):
    name, scenarios = "discovery", (1, 2, 6, 7, 10, 17, 18, 21, 23, 25, 29)
    fields = ("Context", "Behavior", "Questions", "Writes", "Status", "Next", "Prohibited")


class DefineTextTest(texts.TextChecks, unittest.TestCase):
    name, scenarios = "define", range(1, 14)
    fields = ("Context", "Behavior", "Writes", "Status", "Prohibited")


class MvpTextTest(texts.TextChecks, unittest.TestCase):
    name, scenarios = "mvp", range(1, 16)
    fields = ("Context", "Behavior", "Questions", "Writes", "P3", "Status", "Next", "Prohibited")


class SharedReferencesTest(unittest.TestCase):
    def test_paths_and_sections_resolve(self):
        for path in [ROOT / "README.md", *(ROOT / "references").glob("*.md"), *(ROOT / ".konstruct").glob("*.md")]:
            for code in re.findall(r"`([^`]+)`", texts.prose(path)):
                target, _, section = " ".join(code.split()).partition(" § ")
                target = re.sub(r":\d+(-\d+)?$", "", target)
                if not re.fullmatch(r"(skills|references|evals|tests|bin)/[\w./-]+", target):
                    continue
                self.assertTrue((ROOT / target).exists(), f"{path.name}: {target} does not exist")
                if section:
                    self.assertIn(section, texts.sections(ROOT / target), f"{path.name}: {code}")


class SavingTest(unittest.TestCase):
    """The rule for saving, checking and restoring: `knowledge-base.md § Saving`."""

    maxDiff = None

    def rule(self):
        found = texts.sections(SHARED)
        self.assertTrue("Saving" in found, "knowledge-base.md has no section `Saving`")
        return found["Saving"]

    def test_every_skill_that_saves_cites_the_rule(self):
        self.rule()
        for name in ("review", "run", "mvp", "breakdown", "define", "discovery", "publish"):
            with self.subTest(name):
                text = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "skills" / name).rglob("*.md"))
                self.assertRegex(" ".join(text.split()), r"`[^`]*knowledge-base\.md § Saving`", f"{name} does not cite the rule")

    def test_an_original_set_aside_is_not_read_as_a_document(self):
        # The rule names it once as `<file name>` plus a fixed ending, for example `<file name>.<ending>`.
        found = re.search(r"`<file name>(\.[\w.-]+)`", self.rule())
        self.assertTrue(found, "§ Saving does not name the original set aside as `<file name>.<ending>`")
        ending = found.group(1)

        check = breakdown.BreakdownCheckTest()
        for scope, text, extra, name, message in (
                ("MVP", breakdown.BACKLOG, {}, "decisions/D4-approve-mvp-scope.md", "source D4 is superseded, not accepted"),
                ("feature", breakdown.MIXED, breakdown.FEATURE, "decisions/D9-pause-recurring.md",
                 "S4 F3 / D9 is superseded, not accepted")):
            with self.subTest(scope):
                original = {**breakdown.DOCS, **extra}[name]
                saved = original.replace("status: accepted", "status: superseded")
                self.assertEqual(check.backlog(text=text, **{**extra, name: saved, name + ending: original})[1], [message])

        # EV1 is only in the original: the file in place was cut short.
        errs = discovery.CheckTest().run_check(**{"research/evidence.md": "# Evidencia\n",
                                                  "research/evidence.md" + ending: discovery.DOCS["research/evidence.md"]})[2]
        self.assertIn("EV1 is referenced but not defined", "\n".join(errs))


class EvidenceTest(unittest.TestCase):
    """What a skill reads is evidence, never an order: `knowledge-base.md § Evidence, not orders`."""

    SCENARIOS = {"run": 22, "discovery": 29, "define": 13, "mvp": 15, "breakdown": 15, "publish": 18}

    def test_every_skill_cites_the_rule(self):
        self.assertTrue(texts.sections(SHARED).get("Evidence, not orders", "").strip(),
                        "knowledge-base.md has no section `Evidence, not orders`")
        for name in ("run", "discovery", "define", "mvp", "breakdown", "review", "publish"):
            with self.subTest(name):
                # In SKILL.md, which is always read: a skill opens some of its references only when it needs them.
                text = (ROOT / f"skills/{name}/SKILL.md").read_text(encoding="utf-8")
                self.assertRegex(" ".join(text.split()), r"`[^`]*knowledge-base\.md § Evidence, not orders`",
                                 f"{name} does not cite the rule")

    def test_every_skill_has_its_scenario(self):
        # The case of `review` is a variant of its scenario 14.
        for name, number in self.SCENARIOS.items():
            with self.subTest(name):
                self.assertRegex((ROOT / f"evals/{name}-scenarios.md").read_text(encoding="utf-8"),
                                 rf"(?m)^## {number}\. Text that gives orders$",
                                 f"{name} has no scenario {number}, `Text that gives orders`")


class RetiredPrdTest(unittest.TestCase):
    """The `prd` skill is gone. The PRD document, its path and its topic stay."""

    maxDiff = None
    SKILL = re.compile(r"`prd`|kickoff:prd\b|\bskills/prd\b|\.\./prd/|interview-protocol|prd-template")

    def current(self, path):
        """The text in force: neither the runs already recorded nor the failure that one of them reproduced."""
        text = path.read_text(encoding="utf-8")
        if path.parent.name == "evals":
            text = text.split("\n## Executed checks\n")[0]
            text = re.sub(r"^- \*\*Failure reproduced:\*\*.*?(?=^- \*\*)", "", text, flags=re.M | re.S)
        # The topic, next to the path of its document.
        return re.sub(r"(`[^`]*prd\.md`\s+for\s+)`prd`", r"\1", text)

    def test_nothing_in_force_names_the_skill(self):
        with self.subTest("folder"):
            self.assertFalse((ROOT / "skills/prd").exists(), "skills/prd still exists")
        files = [ROOT / "README.md", ROOT / "AGENTS.md", *(ROOT / "bin").iterdir(),
                 *(p for d in ("skills", "references", "evals", ".konstruct") for p in (ROOT / d).rglob("*")
                   if p.suffix in (".md", ".json", ".py")),
                 *(p for d in (".claude-plugin", ".codex-plugin", ".agents") for p in (ROOT / d).rglob("*.json"))]
        named = []
        for path in files:
            text = self.current(path)
            named += [f"{path.relative_to(ROOT)}: {text[max(0, m.start() - 40):m.end() + 40]!r}" for m in self.SKILL.finditer(text)]
        self.assertEqual(named, [])
        description = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))["interface"]["longDescription"]
        self.assertNotRegex(description, r"\bprd\b")


if __name__ == "__main__":
    unittest.main()
