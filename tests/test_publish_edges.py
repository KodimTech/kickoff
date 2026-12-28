"""python3 -m unittest discover -s tests"""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("publish_tests", ROOT / "tests/test_publish.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
swap, FakeTracker = base.swap, base.FakeTracker


class PublishEdgesTest(base.PublishCase):
    """Cases of publish.py that the acceptance tests do not reach."""

    def test_no_text_of_an_item_is_lost(self):
        self.product(swap(base.MVP_BATCH, ("### S2. Enviar un pedido\n\n", "### S2. Enviar un pedido\n\nPedido por Ana.\n\n"),
                          ("entrega el producto elegido\n", "entrega el producto elegido\n\n#### Notas\n\nHablar con cocina.\n")))
        tracker = FakeTracker()
        self.assertEqual(self.plan(tracker)["unchecked"], [])
        self.authorize(tracker)
        self.execute(tracker)
        for part in ("Pedido por Ana.", "#### Notas\n\nHablar con cocina."):
            self.assertIn(part, tracker.titled("S2")["body"])
        self.assertTrue(self.finish(tracker)["saved"])
        self.assertEqual(self.plan(tracker)["drift"], [])
        self.assertEqual(base.base.check.check(self.repo)[1], [])

    def test_a_link_is_rewritten_only_where_it_is_one(self):
        line = "- Pedido vacío: no se envía, según [la regla](<../domains/orders.md>) y [Ana](https://acme.test/a).\n  ```\n  avisos[i](cliente)\n  ```\n"
        self.product(swap(base.MVP_BATCH, ("- Pedido vacío: no se envía e informa el motivo.\n", line)))
        self.authorize(FakeTracker())
        body = next(op["body"] for op in self.plan(FakeTracker())["pending"] if op["id"] == "S3")
        self.assertIn(swap(line, ("../domains", ".kickoff/domains")), body)
        # One that leaves the repository exists only on this machine.
        self.product(swap(base.MVP_BATCH, ("informa el motivo.", "informa el [motivo](../../../).")))
        self.assertBlocked(self.plan(FakeTracker()), ("private", "S3", "breakdown"))

    def test_a_published_batch_that_is_already_retained_is_still_the_current_one(self):
        # `breakdown` retains it when only its approval changed (batches.md § Published, steps 1 and 2).
        tracker = self.published()
        text = self.backlog.read_text(encoding="utf-8")
        refs = [f"{i} ({tracker.titled(i)['ref']})" for i in ("E1", "S1", "S2", "E2", "S3")]
        kept = f"\n## Published batches\n\n- Source: D4 · Decision: D7 · Items: {', '.join(refs[:3])},\n  {', '.join(refs[3:])}\n"
        self.backlog.write_text(text + kept, encoding="utf-8")
        plan = self.plan(tracker)
        self.assertEqual((plan["status"], [i["id"] for i in plan["items"]]), ("published", ["E1", "S1", "S2", "E2", "S3"]))
        self.backlog.write_text(swap(text, (f"Tracker: {tracker.titled('S2')['ref']}\n", "")) + kept, encoding="utf-8")
        self.assertBlocked(self.plan(tracker), ("reference", "S2", None))
        # Retained by another decision, wrapped line included, it is history.
        self.backlog.write_text(text + swap(kept, ("Decision: D7", "Decision: D6")), encoding="utf-8")
        self.assertEqual(self.plan(tracker)["items"], [])

    def test_what_was_not_read_proves_nothing(self):
        self.product()
        self.authorize(FakeTracker())
        # It could be the ticket of any item of the batch.
        self.assertBlocked(self.plan(FakeTracker({"ref": "STORE-9", "title": "S1. Consultar el catálogo del día"})), ("tracker", None, None))
        for field in ("parent", "blocked_by"):
            with self.subTest(field):
                tracker = FakeTracker()
                self.execute(tracker)
                del tracker.titled("S2")[field]
                self.assertBlocked(self.plan(tracker), ("tracker", "S2", None))

    def test_a_ticket_of_a_stranger_that_was_not_read_stops_nothing(self):
        self.product(destination=base.GITHUB)
        plan = self.plan(FakeTracker({"ref": "acme/store#9", "title": "Una duda", "trusted": False}, project_id=base.GITHUB["project_id"]))
        self.assertEqual((plan["status"], plan["foreign"]), ("unauthorized", []))

    def test_a_saved_reference_counts_whoever_created_it(self):
        # Who published the earlier batch may have left the project since.
        self.product(base.FEATURE_BATCH, **base.FEATURE_DOCS)
        tracker = base.history()
        for item in tracker.items:
            item["trusted"] = False
        plan = self.plan(tracker)
        self.assertEqual((plan["status"], plan["problems"], plan["foreign"]), ("unauthorized", [], []))

    def test_only_text_that_goes_in_no_ticket_is_named(self):
        # `Changes` and `Published batches` are the format's, and a heading without text says nothing.
        dropped = swap(base.FEATURE_BATCH, ("### S3. Impedir un pedido vacío", "### S3. Impedir un pedido vacío — dropped (D9): se retira"),
                       ("### S4. ", "### Notas\n\nDe S3.\n\n### Vacío\n\n### S4. "))
        self.product(dropped + "\n## Vacía\n\n### Nada\n", **base.FEATURE_DOCS)
        plan = self.plan(base.history())
        self.assertEqual((plan["status"], plan["problems"], len(plan["unchecked"])), ("unauthorized", [], 1))
        self.assertIn("Notas", plan["unchecked"][0])
        # Nor does a line of signs after the reference.
        self.product(swap(base.FEATURE_BATCH, ("Tracker: STORE-1\n", "Tracker: STORE-1\n\n---\n")), **base.FEATURE_DOCS)
        self.assertEqual(self.plan(base.history())["unchecked"], [])
        # The items under a heading that groups them still have their ticket.
        self.product(swap(base.MVP_BATCH, ("### S2. ", "## Envío\n\n### S2. ")))
        plan = self.plan(FakeTracker())
        self.assertEqual((plan["problems"], plan["unchecked"]), ([], []))
        # A heading deeper than the one beside the story is not of the story either.
        self.product(swap(base.MVP_BATCH, ("### S2. ", "### Notas\n\n#### Cobro\n\nNunca dos veces.\n\n### S2. ")))
        plan = self.plan(FakeTracker())
        self.assertBlocked(plan, ("coverage", None, "breakdown"))
        self.assertIn("Cobro", plan["problems"][0]["detail"])

    def test_the_index_is_only_ids_titles_links_and_signs(self):
        e1 = "## E1. Recibir"
        dropped = swap(base.MVP_BATCH, ("### S1. Consultar el catálogo del día", "### S1. Consultar el catálogo del día — dropped (D3): se retira"),
                       ("Covers: H2 AC1, orders R1", "Covers: H1 AC1, H2 AC1, orders R1"))
        for entry, said in (("1. [E1](<#e1>): S1–S2\n2. *E2*\n\n---\n", 0), ("- S1. Consultar el catálogo del día\n", 0),
                            ("- S2 `nunca dos veces`\n", 1), ("- S2\n  nunca dos veces\n", 1), ("- [S2](#s2): nunca dos veces\n", 1),
                            ("- [Reglas](../domains/orders.md)\n", 1), ("```\n# nunca dos veces\n```\n", 1), ("### Reglas\n", 0)):
            with self.subTest(entry):
                self.product(swap(dropped, (e1, f"## Índice\n\n{entry}\n{e1}")))
                self.assertEqual(len(self.plan(FakeTracker())["unchecked"]), said)
        # A comment in the front matter is neither a heading nor a text.
        self.product(header="open_findings: 0\n# quien revisa: Ana")
        self.assertEqual(self.plan(FakeTracker())["unchecked"], [])

    def test_a_published_batch_is_verified_without_who_created_its_tickets(self):
        tracker = self.published()
        for item in tracker.items:
            del item["trusted"]
        plan = self.plan(tracker)
        self.assertEqual((plan["status"], [(p["code"], p["id"]) for p in plan["problems"]]), ("published", []))
        # A copy that is no reference of the backlog is another matter.
        tracker.items.append({**tracker.titled("S1"), "ref": "STORE-66"})
        plan = self.plan(tracker)
        self.assertEqual((plan["status"], [(p["code"], p["id"]) for p in plan["problems"]]), ("unverified", [("tracker", "S1")]))
        self.assertIn("STORE-66", plan["problems"][0]["detail"])

    def test_routes_together_are_not_a_path(self):
        for text in ("`/home/promos`,`/home/ofertas`", "/home/promos,/home/ofertas", "https://file/x", "(~/.ssh/config)"):
            self.assertIsNone(self.publish.PRIVATE.search(text), text)
        for text in ("(~/pedidos/config)", "FILE:///srv/x", r"c:\users\ana", "/home/ana/.ssh"):
            self.assertIsNotNone(self.publish.PRIVATE.search(text), text)

    def test_a_ticket_that_comes_in_two_pages_is_one(self):
        self.product()
        tracker = FakeTracker()
        self.authorize(tracker)
        self.execute(tracker)
        plan = self.plan(tracker.snapshot(items=tracker.items + tracker.items[:2]))
        self.assertEqual((plan["status"], plan["problems"]), ("complete", []))

    def test_one_ticket_is_not_two_items(self):
        self.product(swap(base.FEATURE_BATCH, ("Tracker: STORE-3\n", "Tracker: STORE-1\n"), ("S2 (STORE-3)", "S2 (STORE-1)")), **base.FEATURE_DOCS)
        plan = self.plan(base.history())
        self.assertEqual((plan["status"], {p["code"] for p in plan["problems"]}), ("blocked", {"reference"}))

    def test_another_target_after_a_partial_attempt_is_one_difference(self):
        self.product()
        tracker = FakeTracker()
        self.authorize(tracker)
        self.interrupt(tracker, 5, False)
        spanish = {**base.TARGET, "headings": {"Outcome": "Resultado"}}
        plan = self.plan(tracker, spanish)
        self.assertEqual((plan["status"], len(plan["differences"]), plan["counts"]["update"]), ("unauthorized", 1, 5))
        self.record(plan)
        self.execute(tracker, spanish)
        self.assertEqual((self.finish(tracker, spanish)["status"], len(tracker.items)), ("published", 5))

    def test_a_title_quoted_by_the_authorization_accepts_no_finding(self):
        text = swap(base.MVP_BATCH, ("### S1. Consultar el catálogo del día", "### S1. Resolver RV1, D5"))
        d5 = "---\nstatus: accepted\ndate: 2026-12-19\n---\n# D5. Accept RV1\n\nDecision: S2 no dice el plazo.\nScope: D4; RV1\n"
        docs = {"decisions/D5-accept.md": d5}
        self.product(text, **docs)
        recorded = self.plan(FakeTracker())["authorization"]
        self.assertIn("RV1, D5", recorded)
        self.product(text + base.FINDING, header="open_findings: 1", **docs)
        self.d7.write_text(self.d7.read_text(encoding="utf-8") + "\n" + recorded + "\n", encoding="utf-8")
        self.assertBlocked(self.plan(FakeTracker()), ("findings", "RV1", "breakdown"))

    def test_an_authorization_that_cannot_be_read_authorizes_nothing(self):
        self.product()
        self.authorize(FakeTracker())
        text = self.d7.read_text(encoding="utf-8")
        self.d7.write_text(text + "\n```json kickoff-publication\n{\"destination\": \n```\n", encoding="utf-8")
        self.assertEqual(self.plan(FakeTracker())["status"], "unauthorized")
        self.assertEqual(json.loads(self.publish.RECORDED.findall(text)[-1])["destination"], base.DESTINATION)


if __name__ == "__main__":
    unittest.main()
