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

    def test_a_sign_after_another_disk_is_not_a_folder(self):
        for text in (r'"Opción B:\"Sí\""', r"Opción B:\*Sí\*", "https://acme.test/D:/fotos", "B:/ y C:/"):
            self.assertIsNone(self.publish.PRIVATE.search(text), text)
        for text in (r"D:\n-viejo\ana", r"Opción B:\n- uno", r"B:\r\nSí", r"D:\t.txt", "D:/nAna/x", r"D:\/clientes\/ana", r"(E:\ana)", "`d:/ana`"):
            self.assertIsNotNone(self.publish.PRIVATE.search(text), text)

    def test_only_the_folders_of_the_system_are_let_through(self):
        for text in (r"C:\Program Files (x86)\Acme\a.exe", r'"C:\\Windows\\System32"', r"C:\ProgramData\Acme", r"Está en C:\Windows."):
            self.assertIsNone(self.publish.PRIVATE.search(text), text)
        for text in (r"C:\Windows.old\Users\ana", r"C:\Windows-ana\x", r"C:\Users\ana", r"\\?\C:\clientes\ana"):
            self.assertIsNotNone(self.publish.PRIVATE.search(text), text)

    def test_the_end_of_the_italics_is_not_a_file(self):
        for route in ("_/home/promos/_", "__/home/promos/__.", "(_/home/promos/_)", "_~/_"):
            with self.subTest(route):
                self.assertIsNone(self.publish.private(f"Abre {route} y mira"))
        for path in ("_/home/ana/_notas_", "/home/ana/__init__.py", "/home/ana/_/x", "/mnt/d/_-clientes/x", "_/c:/clientes_"):
            with self.subTest(path):
                self.assertIsNotNone(self.publish.private(f"Abre {path} y mira"))

    def test_code_inside_a_line_opens_no_sample(self):
        s1, s3 = "aparece como agotado.\n", "no se envía e informa el motivo.\n"
        for line in ("  - ```npm test``` corre los tests.\n", "  ```npm test``` corre los tests.\n"):
            with self.subTest(line):
                self.product(swap(base.MVP_BATCH, (s1, s1 + line), (s3, f"{s3}  ```\n  ejemplo\n  ```\n")))
                plan = self.plan(base.FakeTracker())
                self.assertEqual((plan["status"], plan["problems"]), ("unauthorized", []))

    def test_the_whole_chain_of_a_cycle_is_said_in_order(self):
        self.product(base.FEATURE_BATCH, **base.FEATURE_DOCS)
        tracker = base.history()
        self.authorize(tracker)
        self.interrupt(tracker, 1, False)
        ours = tracker.titled("S4")["ref"]
        # Two ways lead to the same ticket, one of them through a circle of others.
        tracker.items.append(base.ticket("STORE-90", "De otro equipo", blocked_by=["STORE-3", "STORE-2"], trusted=True))
        tracker.items.append(base.ticket("STORE-404", "De otro proyecto", trusted=True))
        tracker.item("STORE-3")["blocked_by"] = ["STORE-404", "STORE-90", "STORE-2"]
        self.assertEqual(self.plan(tracker)["status"], "ready")
        tracker.item("STORE-2")["blocked_by"] = [ours]
        plan = self.plan(tracker)
        self.assertBlocked(plan, ("relation", "S4", None))
        self.assertTrue(plan["problems"][0]["detail"].endswith(f": {ours} → STORE-3 → STORE-2 → {ours}"), plan["problems"][0]["detail"])

    def test_the_epic_of_a_stranger_is_not_the_epic_of_its_stories(self):
        # Putting its line back would not make it the epic: the stories are the ones that have to move.
        tracker = base.FakeTracker()
        self.product()
        self.authorize(tracker)
        self.interrupt(tracker, 5, False)
        tracker.titled("E1")["trusted"] = False
        plan = self.plan(tracker)
        self.assertEqual(plan["foreign"], [{"id": "E1", "ref": tracker.titled("E1")["ref"]}])
        self.assertBlocked(plan, *(("edited", i, None) for i in ("S1", "S2")))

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

    def test_an_original_of_somebody_else_that_cannot_go_back_is_kept_and_named(self):
        tracker = base.FakeTracker()
        self.product()
        self.authorize(tracker)
        self.execute(tracker)
        approved, replace = self.backlog.read_bytes(), os.replace

        def raced(old, new):
            replace(old, new)  # another session moves the backlog over the name that this save took
            raise OSError("disk error")
        with mock.patch("os.replace", raced), mock.patch("os.link", side_effect=OSError("this disk has no links")):
            result = self.finish(tracker)
        left = list(self.backlog.parent.iterdir())
        self.assertEqual((result["saved"], [p.read_bytes() for p in left]), (False, [approved]))
        self.assertIn(f"{left[0].name} is left in the repository", result["problems"][0]["detail"])

    @unittest.skipIf(os.name == "nt", "it needs a permission to make links")
    def test_a_link_that_leads_to_itself_does_not_break_the_save(self):
        # Older versions of Python raise something that is not an OSError when they resolve one.
        tracker, put = base.FakeTracker(), self.publish.put
        self.product()
        self.authorize(tracker)
        self.execute(tracker)
        loop = self.repo / ".kickoff/loop.md"

        def linked(path, content, mode):
            put(path, content, mode)
            if path.name == "backlog.md":
                loop.symlink_to(loop.name)
        with mock.patch.object(self.publish, "put", linked):
            self.assertEqual(self.finish(tracker)["status"], "published")
        self.assertEqual([p.name for p in self.backlog.parent.iterdir()], ["backlog.md"])

    @unittest.skipIf(os.name == "nt", "it needs a permission to make links")
    def test_a_folder_that_is_a_link_is_not_walked_whole(self):
        # It may lead to a whole disk: only its first level is looked at.
        self.product()
        shared = self.repo / "shared"
        (shared / "deep").mkdir(parents=True)
        for name in ("pause.md", "deep/other.md"):
            (shared / name).write_text("x", encoding="utf-8")
        (self.repo / ".kickoff/features").symlink_to(shared, target_is_directory=True)
        found = [name for name in self.publish.sources(self.repo, set()) if "features" in name]
        self.assertEqual(found, [os.path.join(".kickoff", "features", "pause.md")])


if __name__ == "__main__":
    unittest.main()
