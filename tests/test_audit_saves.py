"""python3 -m unittest discover -s tests"""
import importlib.util
import json
import shlex
import tempfile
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

    def test_a_save_is_in_the_background_until_a_wait_before_the_check(self):
        save, check = "(sleep 1; printf new > .kickoff/a.md)", "python3 check.py ."
        for command, running in ((f"{save} &\n{save} &\nwait\n{check}", False), (f"{save} &\necho saved\nwait\n{check}", False),
                                 (f"{save} &\necho wait\n{check}", True), (f"{save} &\n{check}\nwait\n{check}", False),
                                 (f"{save} && {check} &\nwait", False)):
            with self.subTest(command):
                self.assertEqual(audit.in_background(command), running)

    def test_text_is_neither_a_background_save_nor_a_wait(self):
        save, slow, check = "printf new > .kickoff/a.md", "(sleep 1; printf new > .kickoff/a.md)", "python3 check.py ."
        for command, running in ((f"printf '# Vision\nresearch & evidence\n' > .kickoff/a.md && {check}", False),
                                 (f"# save & check, the user's edit stays\n{save}\n{check}", False),
                                 (f"cat > .kickoff/a.md <<'EOF'\nthe user's R &\nD\nEOF\n{check}", False),
                                 (f"{slow} &\nprintf 'a\nwait for the owner\n' > /tmp/note\n{check}", True),
                                 (f"{slow} &\n# don't\nwait-for-it.sh db\n{check}", True),
                                 (f'{slow} &\nwait "$!"\n{check}', False)):
            with self.subTest(command):
                self.assertEqual(audit.in_background(command), running)

    def test_a_codex_command_is_read_without_its_shell(self):
        script = "python3 - <<'PY' &\nopen(\".kickoff/a.md\", 'x').write('R & D')\nPY\npython3 check.py ."
        for command in (script, shlex.join(["bash", "-lc", script]), shlex.join(["/bin/zsh", "-lc", script])):
            with self.subTest(command), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "d1-start.jsonl"
                path.write_text(json.dumps({"type": "item.completed", "item": {"type": "command_execution", "command": command}}))
                self.assertEqual(audit.events(path), [("bash", script)])
                self.assertTrue(audit.in_background(script))
