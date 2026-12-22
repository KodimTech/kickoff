import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class DirectLaunchTest(unittest.TestCase):
    def check(self, name, claude_model, claude_effort, codex_model, codex_effort):
        skill = ROOT / f"skills/{name}/SKILL.md"
        metadata = skill.read_text().split("---", 2)[1]
        with tempfile.TemporaryDirectory() as product:
            codex = Path(product) / "codex"
            codex.write_text('#!/bin/sh\npwd -P\nprintf "%s\\n" "$@"\n')
            codex.chmod(0o755)
            request = "I’d charge $49 for this; what next?"
            output = subprocess.check_output(
                [ROOT / f"bin/kickoff-{name}", request], cwd=product,
                env=dict(os.environ, PATH=product + os.pathsep + os.environ["PATH"]),
                text=True,
            )
            cwd, model_flag, model, config_flag, effort, prompt = output.splitlines()
            self.assertEqual(Path(cwd), Path(product).resolve())
            self.assertEqual((model_flag, model), ("--model", codex_model))
            self.assertEqual((config_flag, effort), ("-c", f'model_reasoning_effort="{codex_effort}"'))
            self.assertIn(f"\n  codex_direct_model: {codex_model}\n", metadata)
            self.assertIn(f"\n  codex_direct_reasoning_effort: {codex_effort}\n", metadata)
            self.assertIn(f"\nmodel: {claude_model}\n", metadata)
            self.assertIn(f"\neffort: {claude_effort}\n", metadata)
            self.assertIn(f"kickoff:{name} ", prompt)
            self.assertIn(str(skill), prompt)
            self.assertTrue(prompt.endswith(request))

    def test_discovery(self):
        self.check("discovery", "claude-opus-5-5", "medium", "gpt-6.3-astra", "low")

    def test_mvp(self):
        self.check("mvp", "claude-sonnet-5-6", "high", "gpt-6.3-astra", "high")
