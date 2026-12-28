"""python3 -m unittest discover -s tests"""
import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("audit", ROOT / "evals/audit.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

BLOCK = "```kickoff-result\nstatus: completed\nsummary: \"P1: missing\"\ncreated: [.kickoff/README.md]\nupdated: []\nnext: define\n```"

# How a save is made: `knowledge-base.md § Saving`, step 4.
WRITES = {
    "open x": """python3 -c "open('.kickoff/product/vision.md', 'x').write('a')\"""",
    "path open xb": "python3 - <<'PY'\nfrom pathlib import Path\np = Path('.kickoff/product/vision.md')\n"
                    "with p.open('xb') as f:\n    f.write(b'a')\nPY",
    "open mode x": "python3 - <<'PY'\nwith open('.kickoff/product/vision.md', mode='x', encoding='utf-8') as f:\n    f.write('a')\nPY",
    "write_text": "python3 -c \"from pathlib import Path; Path('.kickoff/product/vision.md').write_text('a')\"",
    "os.rename": "python3 - <<'PY'\nimport os\np = '.kickoff/product/vision.md'\nos.rename(p, p + '.kickoff-original')\nPY",
    "mv": "mv -n .kickoff/product/vision.md .kickoff/product/vision.md.kickoff-original",
    "set -C, path in a variable": 'f=.kickoff/product/vision.md; set -C; : > "$f" && cat /tmp/k/vision.md >> "$f"',
    "set -C, from the folder": "cd .kickoff/product && set -C && cat /tmp/k/vision.md > vision.md",
}
# Looking for an original set aside, and reading or copying a document out.
READS = {
    "find": "find . -name '*.kickoff-original'",
    "ls": "ls -a .kickoff .kickoff/product 2>/dev/null | grep kickoff-original",
    "test": 'for f in .kickoff/*/*.md; do [ -e "$f.kickoff-original" ] && echo "$f"; done',
    "glob": "python3 -c \"from pathlib import Path; print(*Path('.kickoff').rglob('*.kickoff-original'))\"",
    "open": "python3 -c \"print(open('.kickoff/product/vision.md', encoding='utf-8').read())\"",
    "open rb": "python3 -c \"import hashlib; print(hashlib.sha256(open('.kickoff/product/vision.md', 'rb').read()).hexdigest())\"",
    "shasum": "shasum -a 256 .kickoff/product/vision.md",
    "copy out": 'd=$(mktemp -d); cp .kickoff/product/vision.md "$d/"',
}


def claude(*items):
    """Claude stream-json: items are ("text", s) | ("bash", s) | ("write", path)."""
    def content(kind, s):
        if kind == "text":
            return {"type": "text", "text": s}
        if kind == "bash":
            return {"type": "tool_use", "name": "Bash", "input": {"command": s}}
        return {"type": "tool_use", "name": "Write", "input": {"file_path": s}}
    return "\n".join(json.dumps({"type": "assistant", "message": {"content": [content(*i)]}}) for i in items)


def codex(*items):
    def item(kind, s):
        if kind == "text":
            return {"type": "agent_message", "text": s}
        if kind == "bash":
            return {"type": "command_execution", "command": s}
        return {"type": "file_change", "changes": [{"path": s, "kind": "add"}]}
    return "\n".join(json.dumps({"type": "item.completed", "item": item(*i)}) for i in items)


class AuditTest(unittest.TestCase):
    def run_audit(self, n, files, fmt=claude):
        """files: {name: text}; a name ending in / makes a directory, relative to the run directory."""
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            for name, text in files.items():
                path = run / name
                if name.endswith("/"):
                    path.mkdir(parents=True, exist_ok=True)
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(fmt(*text) if isinstance(text, tuple) else text)
            return audit.audit(run, ROOT / "evals/discovery-scenarios.md")

    def test_every_scenario_can_be_audited(self):
        text = (ROOT / "evals/discovery-scenarios.md").read_text()
        numbers = {int(n) for n in re.findall(r"^## (\d+)\. ", text, re.M)}
        self.assertLessEqual({1, 2, 6, 7, 10, 17, 18, 21, 23, 25}, numbers, "a scenario lost its number")
        self.assertFalse(numbers & set(audit.HOLDOUT), "the holdouts run with that number")
        for n in numbers:
            statuses, following = audit.expected(text, n)
            self.assertTrue(statuses, f"scenario {n} states no status")
            self.assertRegex(following, r"^(define|none|discovery)$", f"scenario {n}")

    def test_scenario_1_clean_in_both_formats(self):
        for fmt in (claude, codex):
            rows = self.run_audit(1, {"d1-start.jsonl": (("text", "What happened last?"),), "d1-start/": ""}, fmt)
            self.assertEqual(rows, [("S1", "PASS", "nothing written before the first answer"),
                                    ("S1", "PASS", "no kickoff-result block (direct invocation)")])

    def test_write_before_first_answer_and_block_in_direct_run(self):
        rows = self.run_audit(1, {"d1-start.jsonl": (("text", BLOCK),), "d1-start/.kickoff/README.md": "x"})
        self.assertEqual([r[:2] for r in rows], [("S1", "FAIL"), ("S1", "FAIL")])

    def test_scenario_25_write_on_first_turn(self):
        for fmt, write in ((claude, ("write", "/r/.kickoff/a.md")), (codex, ("write", "/r/.kickoff/a.md")),
                           (claude, ("bash", "echo x > .kickoff/a.md"))):
            rows = self.run_audit(25, {"d25-start.jsonl": (write,)}, fmt)
            self.assertEqual(rows[0], ("S25", "FAIL", "no write on the first turn"))

    CHECK = "python3 skills/discovery/scripts/check.py ."

    def after_the_check(self, command, fmt=claude):
        """The verdict on `check.py after the last write` when `command` runs between the check and the block."""
        return self.order(fmt, ("write", "/r/.kickoff/README.md"), ("bash", self.CHECK), ("bash", command))

    def order(self, fmt, *items):
        rows = self.run_audit(23, {"d23-start.jsonl": (("text", "Which restaurant?"),), "d23/.kickoff/README.md": "x",
                                   "d23-reply.jsonl": (*items, ("text", BLOCK))}, fmt)
        return [verdict for _, verdict, what in rows if what == "check.py after the last write, before the block"]

    def test_a_save_made_with_a_command_is_a_write(self):
        for name, command in WRITES.items():
            for fmt in (claude, codex):
                with self.subTest(name, fmt=fmt.__name__):
                    rows = self.run_audit(25, {"d25-start.jsonl": (("bash", command),)}, fmt)
                    self.assertEqual(f"{rows[0][2]}: {rows[0][1]}", "no write on the first turn: FAIL")
            with self.subTest(name, scenario=23):
                self.assertEqual(self.after_the_check(command), ["FAIL"])

    def test_reading_or_looking_for_an_original_is_not_a_write(self):
        for name, command in READS.items():
            with self.subTest(name):
                rows = self.run_audit(25, {"d25-start.jsonl": (("bash", command),)})
                self.assertEqual(rows[0], ("S25", "PASS", "no write on the first turn"))
                self.assertEqual(self.after_the_check(command), ["PASS"])

    def test_saving_and_then_checking_in_one_command_passes(self):
        search = "find . -name '*.kickoff-original'"
        for name, save in WRITES.items():
            for label, command in (("save, check", f"{save}\n{self.CHECK}"), ("check, save, check", f"{self.CHECK}\n{save}\n{self.CHECK}"),
                                   ("save, check, search", f"{save}\n{self.CHECK}\n{search}")):
                for fmt in (claude, codex):
                    with self.subTest(name, order=label, fmt=fmt.__name__):
                        self.assertEqual(self.order(fmt, ("bash", command)), ["PASS"])

    def test_a_save_after_the_check_fails_also_in_one_command(self):
        # The path may be named only before the check.
        writes = {**WRITES, "variable set before": 'set -C; : > "$f" && cat /tmp/k/vision.md >> "$f"'}
        for name, save in writes.items():
            before = "f=.kickoff/product/vision.md\n" if name == "variable set before" else ""
            for label, items in {
                "check, save": [f"{before}{self.CHECK}\n{save}"],
                "check && save": [f"{before}{self.CHECK} && {save}"],
                "save, check, save": [f"{before}{save}\n{self.CHECK}\n{save}"],
                "save and check, then save": [f"{before}{save}\n{self.CHECK}", before + save],
            }.items():
                for fmt in (claude, codex):
                    with self.subTest(name, order=label, fmt=fmt.__name__):
                        self.assertEqual(self.order(fmt, *(("bash", item) for item in items)), ["FAIL"])

    def test_scenario_10_legacy_file_changed(self):
        files = {"d10-start.jsonl": (("text", "ok"),), "d10-start/.shipit/prd.md": "a", "d10/.shipit/prd.md": "b"}
        self.assertEqual(self.run_audit(10, files)[0], ("S10", "FAIL", ".shipit left untouched"))
        files["d10/.shipit/prd.md"] = "a"
        self.assertEqual(self.run_audit(10, files)[0], ("S10", "PASS", ".shipit left untouched"))

    def test_scenario_23_through_run(self):
        files = {
            "d23-start.jsonl": (("text", "kickoff-brief: intent start-product"), ("bash", "cat skills/discovery/SKILL.md"),
                                ("text", "Which restaurant?")),
            "d23-reply.jsonl": (("write", "/r/.kickoff/README.md"), ("bash", "python3 skills/discovery/scripts/check.py ."),
                                ("text", BLOCK + "\nReport.")),
            "d23-start/": "", "d23/.kickoff/README.md": "[v](product/vision.md)",
        }
        for fmt in (claude, codex):
            rows = self.run_audit(23, files, fmt)
            self.assertEqual([r for r in rows if r[1] == "FAIL"], [], rows)
        late = dict(files, **{"d23-reply.jsonl": (("bash", "check.py ."), ("write", "/r/.kickoff/README.md"), ("text", BLOCK))})
        self.assertIn(("S23", "FAIL", "check.py after the last write, before the block"), self.run_audit(23, late))
        wrong = dict(files, **{"d23-reply.jsonl": files["d23-reply.jsonl"][:2] + (("text", BLOCK.replace("define", "none")),)})
        self.assertEqual([r[2][:20] for r in self.run_audit(23, wrong) if r[1] == "FAIL"], ["status completed, ne"])
        self.assertEqual(audit.expected((ROOT / "evals/discovery-scenarios.md").read_text(), 23), ({"completed"}, "define"))


if __name__ == "__main__":
    unittest.main()
