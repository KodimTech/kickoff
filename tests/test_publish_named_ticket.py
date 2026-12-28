import importlib.util
import os
import shutil
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("publish_tests", ROOT / "tests/test_publish.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
swap = base.swap


class NamedTicketTest(base.PublishCase):
    """What the acceptance tests of the same rules do not reach."""

    def test_a_ticket_that_was_shown_and_is_gone_is_not_created_again_without_asking(self):
        for batch, docs, tracker, attempt, item in (("mvp", {}, base.FakeTracker(), 5, "S2"), ("feature", base.FEATURE_DOCS, base.history(), 1, "S4")):
            with self.subTest(batch):
                self.product(*(() if batch == "mvp" else (base.FEATURE_BATCH,)), **docs)
                self.authorize(tracker)
                self.interrupt(tracker, attempt, False)
                self.reapprove()
                self.authorize(tracker)
                gone = tracker.titled(item)
                tracker.items.remove(gone)
                plan = self.plan(tracker)
                self.assertEqual((plan["status"], [d.split(":")[0] for d in plan["differences"]]), ("unauthorized", [item]))
                self.assertIn(gone["ref"], plan["differences"][0])

    def test_a_heading_with_only_signs_in_a_published_story_says_nothing(self):
        self.product(swap(base.FEATURE_BATCH, ("### S4. ", "#### Fin\n\n---\n\n### S4. ")), **base.FEATURE_DOCS)
        self.assertEqual(self.plan(base.history())["unchecked"], [])

    def test_a_drive_letter_in_a_web_address_is_not_a_path(self):
        for text in ("https://acme.test/c:/users/42", "https://c/users/42/orders", "https://wsl.localhost:8080/x", "https://wsl.localhost/x"):
            self.assertIsNone(self.publish.PRIVATE.search(text), text)
        for text in ("/C:/Users/ana/x", r"docs/C:\Users\ana\x", r"C:\/Users\/ana\/x", r"ruta:\\wsl$\Ubuntu\home\ana", "(c:/users/ana/x)", '"/mnt/d/ana/x"'):
            self.assertIsNotNone(self.publish.PRIVATE.search(text), text)

    def test_the_original_stays_beside_a_file_cut_short_that_cannot_be_taken_out(self):
        tracker = base.FakeTracker()
        self.product()
        self.authorize(tracker)
        self.execute(tracker)
        approved, put, rename = self.backlog.read_bytes(), self.publish.put, os.rename
        aside, cut = self.backlog.with_name("backlog.md.kickoff-original"), []

        def full(path, content, mode):
            put(path, content, mode)
            if path == self.backlog.resolve():
                path.write_bytes(content[:40])
                cut.append(path)
                raise OSError("no space left")

        def refuse(old, new):
            if cut and Path(old).name == "backlog.md":
                raise OSError("it cannot be renamed")
            rename(old, new)
        with mock.patch.object(self.publish, "put", full), mock.patch("os.rename", refuse):
            result = self.finish(tracker)
        detail = result["problems"][0]["detail"]
        self.addCleanup(shutil.rmtree, self.publish.re.search(r"is in (\S+), a temporary folder", detail)[1])
        self.assertEqual((result["saved"], aside.read_bytes()), (False, approved))
        for said in ("backlog.md is not what was approved", f"{aside.name} is left in the repository"):
            self.assertIn(said, detail)


if __name__ == "__main__":
    unittest.main()
