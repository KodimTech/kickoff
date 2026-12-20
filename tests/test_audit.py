"""python3 -m unittest discover -s tests"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("audit", ROOT / "evals/audit.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

BLOCK = "```kickoff-result\nstatus: completed\nsummary: \"P1: missing\"\ncreated: [.kickoff/README.md]\nupdated: []\nnext: define\n```"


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
