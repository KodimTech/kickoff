import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class DiscoveryLaunchTest(unittest.TestCase):
    def test_codex_launch(self):
        skill = ROOT / "skills/discovery/SKILL.md"
        metadata = skill.read_text().split("---", 2)[1]
        with tempfile.TemporaryDirectory() as product:
            codex = Path(product) / "codex"
            codex.write_text('#!/bin/sh\npwd -P\nprintf "%s\\n" "$@"\n')
            codex.chmod(0o755)
            request = "I’d charge $49 for this; what next?"
            output = subprocess.check_output(
                [ROOT / "bin/kickoff-discovery", request], cwd=product,
                env=dict(os.environ, PATH=product + os.pathsep + os.environ["PATH"]),
                text=True,
            )
            cwd, model_flag, model, config_flag, effort, prompt = output.splitlines()
            self.assertEqual(Path(cwd), Path(product).resolve())
            self.assertEqual((model_flag, model), ("--model", "gpt-6.3-astra"))
            self.assertEqual((config_flag, effort), ("-c", 'model_reasoning_effort="low"'))
            self.assertIn(f"codex_direct_model: {model}", metadata)
            self.assertIn("codex_direct_reasoning_effort: low", metadata)
            self.assertIn("model: claude-opus-5-5", metadata)
            self.assertIn("effort: medium", metadata)
            self.assertIn(str(skill), prompt)
            self.assertTrue(prompt.endswith(request))
