"""python3 -m unittest discover -s tests"""
import importlib.util
import re
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("breakdown_check_tests", ROOT / "tests/test_breakdown_check.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


class BreakdownFormatTest(unittest.TestCase):
    """What the locked cases of test_breakdown_check.py leave out, on their fixture."""

    def setUp(self):
        self.case = base.BreakdownCheckTest()

    def test_documented_example_passes(self):
        doc = (ROOT / "skills/breakdown/references/backlog-format.md").read_text(encoding="utf-8")
        example = re.search(r"^```md\n(.*?)^```", doc, re.M | re.S).group(1)
        prd = base.DOCS["product/prd.md"].replace("### Catálogo", "### Catalog").replace("### Pedido", "### Orders")
        out, errs = self.case.run_check(**{"planning/backlog.md": example, "product/prd.md": prd})
        self.assertEqual((out, errs), (["P4: met", "H1: S1", "H2: S2", "Uncovered criteria: none"], []))

    def test_documented_reapproval_joins_the_new_stories(self):
        doc = (ROOT / "skills/breakdown/references/backlog-format.md").read_text(encoding="utf-8")
        section = re.search(r"^```md\n(## Published batches\n.*?)^```", doc, re.M | re.S).group(1)
        # S5 already cites D10; S4 is published and reaches it by the documented line.
        text = (base.MIXED.replace("S3, S4", "S3, S4, S5").replace("Covers: F3 / D9", "Tracker: LIN-150\nCovers: F3 / D8")
                + base.FEATURE_STORY.replace("### S4.", "### S5.").replace("F3 / D9", "F3 / D10") + "\n" + section)
        d10 = base.FEATURE["decisions/D9-pause-recurring.md"].replace("# D9.", "# D10.")
        out, errs = self.case.backlog(text=text, **{**base.FEATURE, "decisions/D10-approve-recurring.md": d10})
        self.assertEqual(errs, [])
        self.assertIn("F3 / D10: S4, S5", out)

    def test_scope_with_no_included_requirement_is_not_met(self):
        out, _ = self.case.run_check(**{"product/mvp.md": "---\nstatus: approved\n---\n# MVP\n\nH1 y H2.\n"})
        self.assertEqual(out[0], "P4: missing — .kickoff/product/mvp.md has no In requirement")

    def test_story_listed_in_two_epics(self):
        text = base.BACKLOG + "\n## E2. Avisar al cliente\n\nOutcome: el cliente sabe el estado.\nStories: S3\n"
        self.assertEqual(self.case.backlog(text=text)[1], ["E2 lists S3, which names E1"])

    def test_dropped_item_needs_only_decision_and_reason(self):
        gone = "\n### S4. Repetir un pedido — dropped (D3): nadie lo pidió\n"
        broken = "\nEpic: E1\nLinks: [H3](gone.md)\nDepends on: S9 — nada\n"
        for body in ("", broken):
            self.assertEqual(self.case.backlog(text=base.BACKLOG + gone + body)[1], [])
        epic = "\n## E2. Avisar al cliente — dropped (D3): nadie lo pidió\n\nOutcome: el cliente [sabe](gone.md) el estado.\n"
        self.assertEqual(self.case.backlog(text=base.BACKLOG + epic)[1], [])

    def test_two_cycles_through_one_story(self):
        self.assertEqual(self.case.backlog(("Links: [H1](../product/prd.md#catálogo)\n",
                                            "Links: [H1](../product/prd.md#catálogo)\nDepends on: S2, S3 — avisos\n"),
                                           ("Depends on: S2 —", "Depends on: S1 —"))[1],
                         ["dependency cycle: S1 → S2 → S1", "dependency cycle: S1 → S3 → S1"])

    def test_blank_dropped_item_hides_no_broken_link(self):
        gone = "\n### S4. Repetir un pedido — dropped (D3): nadie lo pidió\n\n"
        for old, new in (("Out of scope: el pago por adelantado.\n", "Out of scope: [H9](gone.md).\n"),
                         ("### S2. Enviar un pedido\n", gone + "### S2. Enviar un pedido\n\n[H9](gone.md)\n"),
                         ("entrega el envío\n", "entrega el envío\n" + gone + "## Changes\n\n- S4: [D3](gone.md)\n")):
            with self.subTest(new):
                text = base.BACKLOG if gone in new else base.BACKLOG + gone
                self.assertEqual(self.case.backlog((old, new), text=text)[1], ["broken link gone.md"])

    def test_source_is_a_decision_id(self):
        self.assertEqual(self.case.backlog(("source: D4", "source: mvp"))[1], ["source 'mvp' is not D<n>"])

    def test_dropped_rule(self):
        orders = base.DOCS["domains/orders.md"].replace("antes del retiro.", "antes del retiro. — dropped (D3): sin plazo")
        self.assertEqual(self.case.run_check(**{"domains/orders.md": orders})[1], ["S2 covers orders R1, which is dropped"])

    def test_feature_decision_without_a_file(self):
        self.assertEqual(self.case.backlog(("F3 / D9", "F3 / D99"), text=base.MIXED, **base.FEATURE)[1],
                         ["S4 F3 / D99 has no decision file"])

    def test_adopted_mvp_wins_over_the_native_one(self):
        d4 = "decisions/D4-approve-mvp-scope.md"
        out, errs = self.case.run_check(**{
            "docs/mvp.md": "# v1\n\n- H1, H2\n", d4: base.DOCS[d4].replace("SHA(product", "SHA(docs").replace(".kickoff/product", "docs"),
            "config.json": '{"version": 1, "sources": [{"path": "docs/mvp.md", "covers": "mvp"}]}'})
        self.assertEqual((out, errs), (["P4: not checked — docs/mvp.md is adopted",
                                        "Uncovered criteria: not checked — docs/mvp.md is adopted"], []))

    def test_approval_without_a_path_is_judged_by_the_mvp_on_file(self):
        d4 = "decisions/D4-approve-mvp-scope.md"
        bare = {d4: base.DOCS[d4].replace("path: .kickoff/product/mvp.md\nsha256: SHA(product/mvp.md)\n", "")}
        adopted = {"docs/mvp.md": "# v1\n\n- H1, H2\n", "product/mvp.md": None,
                   "config.json": '{"version": 1, "sources": [{"path": "docs/mvp.md", "covers": "mvp"}]}'}
        for changes, p4 in ((bare, "P4: met"), ({**bare, **adopted}, "P4: not checked — docs/mvp.md is adopted"),
                            ({**bare, "product/mvp.md": None}, "P4: missing — no story for D4")):
            with self.subTest(p4):
                out, errs = self.case.run_check(**changes)
                self.assertEqual((out[0], errs), (p4, ["source D4 has no path and sha256: its approval cannot be verified"]))

    def test_front_matter_comments(self):
        # knowledge-base.md shows its fields with comments.
        self.assertEqual(self.case.backlog(("status: generated", "status: generated  # sin revisar"),
                                           ("source: D4", "source: D4             # MVP approval")), self.case.run_check())

    def test_adopted_domain_is_not_interpreted(self):
        config = '{"version": 1, "sources": [{"path": "docs/orders.md", "covers": "domain:orders"}]}'
        self.assertEqual(self.case.backlog(("orders R1", "orders R7"), **{
            "docs/orders.md": "# Pedidos\n\n- Plazo de cambio\n", "config.json": config})[1], [])

    def test_repeated_heading_anchor(self):
        prd = base.DOCS["product/prd.md"] + "\n### Catálogo\n\nOtra sección.\n"
        for anchor, expected in (("catálogo-1", []), ("catálogo-2", ["broken link ../product/prd.md#catálogo-2"])):
            with self.subTest(anchor):
                self.assertEqual(self.case.backlog(("#catálogo", f"#{anchor}"), **{"product/prd.md": prd})[1], expected)

    def test_anchors_are_the_ones_github_generates(self):
        prd = base.DOCS["product/prd.md"]
        for old, new, anchor, expected in (
                ("### Catálogo", "### [Catálogo](vision.md)", "#catálogo", []),
                ("### Catálogo", "### Pre-pedido", "#pre-pedido", []),
                ("### Catálogo", "### Catálogo", "#cat%C3%A1logo", []),
                ("## Requirements", "```md\n### Pagos\n```\n\n## Requirements", "#pagos", ["broken link ../product/prd.md#pagos"])):
            with self.subTest(new=new, anchor=anchor):
                self.assertEqual(self.case.backlog(("#catálogo", anchor), **{"product/prd.md": prd.replace(old, new)})[1], expected)

    def test_unformatted_documents_are_reported_or_ignored(self):
        header = "---\nstatus: generated\nsource: D4\n---\n"
        self.assertEqual(self.case.backlog((header, ""))[1],
                         ["status '' is not one of: generated, reviewed, approved, published", "front matter has no source"])
        self.assertEqual(self.case.run_check(**{"decisions/Draft.md": "# Borrador\n"}), self.case.run_check())
        # Only a row with an ID and a disposition is scope.
        mvp = base.MVP + "\n## Risks\n\n| ID | Risk |\n| --- | --- |\n| H2 | Pocos pedidos |\n| Avisos | Later |\n"
        self.assertEqual(self.case.run_check(**{"product/mvp.md": mvp}), self.case.run_check())

    def test_story_number_is_not_an_epic(self):
        self.assertEqual(self.case.backlog(("Epic: E1\nOutcome: un cliente sin", "Epic: E2\nOutcome: un cliente sin"),
                                           ("S1, S2, S3", "S1, S2"))[1], ["S3 names E2, which does not exist"])

    def test_story_order_in_the_file_does_not_matter(self):
        head, s1, s2, s3 = re.split(r"(?=^### )", base.BACKLOG, flags=re.M)
        self.assertEqual(self.case.backlog(text=head + s3 + "\n" + s2 + s1), self.case.run_check())

    def test_optional_fields_are_not_part_of_covers(self):
        optional = "Out of scope: H4, el pago\nPrerequisites: S9, cuenta\nPlanning: primero\nOpen question: H9, ¿se avisa?\n"
        for line in optional.splitlines(keepends=True):
            with self.subTest(line):
                self.assertEqual(self.case.backlog(("Covers: H2 AC3\n", "Covers: H2 AC3\n" + line)), self.case.run_check())

    def test_cycle_inside_another(self):
        self.assertEqual(self.case.backlog(("Depends on: S1 —", "Depends on: S1, S3 —"),
                                           ("Links: [H1](../product/prd.md#catálogo)\n",
                                            "Links: [H1](../product/prd.md#catálogo)\nDepends on: S3 — avisos\n"))[1],
                         ["dependency cycle: S1 → S3 → S2 → S1", "dependency cycle: S2 → S3 → S2"])

    def test_each_closing_dependency_gives_its_shortest_chain(self):
        # S4 and S5 close cycles on S1. S1 → S3 → S4 and S1 → S2 → S3 → S4 also end in S4 → S1: not listed.
        text = base.BACKLOG[:base.BACKLOG.index("### S1.")].replace("S1, S2, S3", "S1, S2, S3, S4, S5") + "".join(
            f"### S{n}. Paso {n}\n\nEpic: E1\nOutcome: un cliente termina.\nAcceptance:\n- Termina.\nCovers: H1 AC1\n"
            f"Links: [H1](../product/prd.md#catálogo)\nDepends on: {wanted} — su resultado\n\n"
            for n, wanted in enumerate(("S2, S3, S5", "S3, S4", "S4", "S1", "S1"), 1))
        self.assertEqual(self.case.backlog(text=text)[1],
                         ["dependency cycle: S1 → S5 → S1", "dependency cycle: S1 → S2 → S4 → S1"])

    def test_fenced_example_is_not_a_story(self):
        for fence in ("```md\n### S9. Ejemplo\n```\n", "- Ejemplo:\n  ```md\n### S9. Ejemplo\n  ```\n",
                      "~~~md\n### S9. Ejemplo\n~~~\n", "- Ejemplo:\n  ~~~\n### S9. Ejemplo\n  ~~~\n", "````md\n```\n### S9. Ejemplo\n```\n````\n",
                      "~~~\n```\n### S9. Ejemplo\n~~~\n", "- ~~~md\n### S9. Ejemplo\n  ~~~\n", "* ```\n### S9. Ejemplo\n  ```\n",
                      "1. ~~~\n### S9. Ejemplo\n   ~~~\n", "~~~\n~~~example\n### S9. Ejemplo\n~~~\n", "```md\n```example\n### S9. Ejemplo\n```\n",
                      "~~~\n### S9. Ejemplo\n~~~  \n"):
            with self.subTest(fence):
                self.assertEqual(self.case.backlog(text=base.BACKLOG + "\n" + fence), self.case.run_check())

    def test_a_fence_that_never_closes_is_not_an_example(self):
        for fence in ("```", "~~~"):
            with self.subTest(fence):
                self.assertEqual(self.case.backlog(text=f"{base.BACKLOG}\n{fence}\n### S5. Otra\n")[1][0],
                                 "S4 is missing: IDs are never deleted, renumbered or reused")
        # A line with its mark and something else does not close it.
        self.assertIn("S4 is missing: IDs are never deleted, renumbered or reused",
                      self.case.backlog(text=f"{base.BACKLOG}\n~~~\n### S5. Otra\n~~~ fin\n")[1])

    def test_a_link_between_backquotes_is_a_sample(self):
        line = "- Pedido vacío: no se envía e informa el motivo.\n"
        for text in ("`[guía](gone.md)`", "``[guía](gone.md)``", "`` `[guía](<gone.md>)` ``", "`npm test` y `[guía](gone.md)`"):
            with self.subTest(text):
                self.assertEqual(self.case.backlog((line, f"{line}- Ayuda: muestra {text}.\n")), self.case.run_check(), "a sample between backquotes is taken as a broken link")
        # Outside the span, or with a backquote that nothing closes, it is a link; so is one whose text is code.
        for text in ("`npm test` y [guía](gone.md)", "`npm test` [guía](gone.md) `fin`", "un ` suelto y [guía](gone.md)", "`` sin cerrar` y [guía](gone.md)", "[`guía`](gone.md)"):
            with self.subTest(text):
                self.assertEqual(self.case.backlog((line, f"{line}- Ayuda: muestra {text}.\n"))[1], ["broken link gone.md"])

    def test_a_span_that_goes_on_in_the_next_line_is_a_sample(self):
        line, link = "- Pedido vacío: no se envía e informa el motivo.\n", "[guía](gone.md)"
        for text in (f"`` una\n  {link} ``", f"`una {link}\n  dos`", f"`una\n  dos\n  {link}\n  tres`", f"`C:\\` y `una\n  {link}`"):
            with self.subTest(text):
                self.assertEqual(self.case.backlog((line, f"{line}- Ayuda: muestra {text}.\n")), self.case.run_check(), "a span that goes on in the next line is taken as a broken link")
        # A paragraph ends the span, whatever ends the paragraph; and an escaped backquote is only a sign.
        for text in (f"un ` suelto\n\n  {link} `", f"un ` suelto\n  \n  {link} `", f"un ` suelto\n- Otra: {link} `", f"un ` suelto\n  1. {link} `", f"un ` suelto\n> {link} `",
                     f"un ` suelto\n#### Nota\n{link} `", f"un ` suelto\n| uno | {link} ` |", f"un ` suelto\n  ***\n  {link} `", f"un ` suelto\n===\n{link} `", f"un ` suelto\n___\n{link} `",
                     f"un ` suelto\n<div>\n{link} `", f"un ` suelto\n  ```\n  uno\n  ```\n  {link} `", f"un ` suelto\n  ~~~\n  uno ` dos\n  ~~~\n  {link}", f"\\` {link} \\`", f"\\` {link} `"):
            with self.subTest(text):
                self.assertIn("broken link gone.md", self.case.backlog((line, f"{line}- Ayuda: muestra {text}\n"))[1], "a loose backquote hides a link")
        # So does the name of the next field, in a story and in an epic.
        for old, new in (("Covers: H1 AC1, H1 AC2\nLinks: [H1](../product/prd.md#catálogo)\n", f"Covers: H1 AC1, H1 AC2 `\nLinks: {link} `\n"),
                         ("Outcome: el cliente pide sin llamar.\nStories: S1, S2, S3\n", f"Outcome: el cliente ` pide.\nStories: S1, S2, S3 {link} `\n")):
            with self.subTest(new):
                self.assertIn("broken link gone.md", self.case.backlog((old, new))[1], "a loose backquote hides the link of the next field")

    def test_a_backquote_that_opens_nothing_hides_no_link(self):
        line, link = "- Pedido vacío: no se envía e informa el motivo.\n", "[guía](gone.md)"
        for text in (f"#### Uso de ` suelto\nVer {link} y `sku`.", f"#### Ver {link} y un ` suelto\ny `sku`.", f"#### Un ` suelto y {link}\ny `sku`.", f"- # Uso de ` suelto\n  Ver {link} y `sku`.",
                     f"Usa \\\\`a` y {link} y `b`.", f"Usa \\``a` y {link} y `b`.", f"#### Uso de \\\\` suelto\nVer {link} y `sku`.", f"#### Un ` suelto\nUsa \\\\`a` y {link} y `b`."):
            with self.subTest(text):
                self.assertIn("broken link gone.md", self.case.backlog((line, f"{line}\n{text}\n\n"))[1], "a loose backquote hides a link")
        for old in ("### S3. Impedir un pedido vacío\n", "## E1. Recibir pedidos sin llamadas\n"):
            with self.subTest(old):
                self.assertIn("broken link gone.md", self.case.backlog((old, f"{old.rstrip()} con `\nVer {link} y `sku`.\n"))[1], "a loose backquote in the title hides a link")
        for text in (f"#### Nota\n`una\n{link}` y `sku`.", f"#### Uso de `{link}`\ny `sku`.", f"Usa \\\\`{link}`.", f"Usa \\\\`una\n{link}`.", f"Usa \\``{link}`."):
            with self.subTest(text):
                self.assertNotIn("broken link gone.md", self.case.backlog((line, f"{line}\n{text}\n\n"))[1], "a sample between backquotes is taken as a broken link")

    def test_another_section_is_not_part_of_the_last_story(self):
        self.assertEqual(self.case.backlog(("Depends on: S2 — entrega el envío\n",
                                            "Depends on: S2\n\n## Changes\n\n- S3 — new: H2 AC3 (D4).\n")), self.case.run_check())

    def test_dropped_is_an_ordinary_word_without_its_mark(self):
        prd = base.DOCS["product/prd.md"].replace("- AC3: un pedido vacío no se envía", "- AC3: dropped orders are not sent")
        self.assertEqual(self.case.backlog(("### S3. Impedir un pedido vacío", "### S3. Refuse dropped orders"),
                                           **{"product/prd.md": prd}), self.case.run_check())
        for name, old, new in (("product/prd.md", "**H2. El cliente envía un pedido.**", "**H2. The customer sees dropped orders.**"),
                               ("domains/orders.md", "### R1. Un pedido se cambia", "### R1. Refuse dropped orders. Un pedido se cambia")):
            with self.subTest(new):
                self.assertIn(old, base.DOCS[name])
                self.assertEqual(self.case.run_check(**{name: base.DOCS[name].replace(old, new)}), self.case.run_check())

    def test_hyphenated_domain(self):
        self.assertEqual(self.case.backlog(("Covers: H2 AC3", "Covers: H2 AC3, pick-up R1"),
                                           **{"domains/pick-up.md": "# Retiro\n\n### R1. Se retira en el local.\n"}), self.case.run_check())

    def test_a_link_without_an_address_is_only_text(self):
        line = "- Pedido vacío: no se envía e informa el motivo.\n"
        try:
            self.assertEqual(self.case.backlog((line, f"{line}- Ayuda: ver [guía](<>).\n")), self.case.run_check())
        except TypeError as error:
            self.fail(f"a link without an address ends in an error of Python: {error}")


class OtherLinkTest(unittest.TestCase):
    """Provisional (KICKOFF-17, round 20): the owner has not said yet whether these forms are an error with any address. Its other half has the same name in test_publish.py."""

    case, LINE = base.BreakdownCheckTest(), "- Pedido vacío: no se envía e informa el motivo.\n"

    def errors(self, said):
        return self.case.backlog((self.LINE, f"{self.LINE}\n{said}\n\n"))[1]

    def test_another_way_to_write_a_link_is_an_error(self):
        for said in ("[1]: {}", "[1]: <{}> 'La guía'", "- [1]: {} (la guía)", "> [1]: {}", "Ver [guía]( {}).", "Ver [guía](\n{}).", "Ver <a href=\"{}\">.", "Ver <A id=x HREF = {}>."):
            for link in ("../product/prd.md", "gone.md", "https://acme.test/guia"):
                with self.subTest(said, link=link):
                    errors = self.errors(said.format(link))
                    self.assertEqual(len(errors), 1, "another way to write a link is no error")
                    self.assertTrue(errors[0].startswith("broken link ") and link in errors[0] and "[text](address)" in errors[0], errors)

    def test_what_is_not_a_link_is_no_error(self):
        for said in ("```\n[1]: gone.md\n```", "Usa `[1]: gone.md` y `[guía]( gone.md)`.", "`<a href=\"gone.md\">`", "[^1]: nota", "- [ ] caso", "[ ]: caso", "[Nota]: el usuario ve algo", "- [Pago]: tarjeta (Visa) o efectivo", "[Nota]: total(x) suma todo", "matriz[0][1]"):
            with self.subTest(said):
                self.assertEqual(self.errors(said), [])

    def test_the_links_after_one_are_still_looked_at(self):
        for said in ("[Nota]: ver [guía](gone.md)", "[^1]: ver [guía](gone.md)", "[1]: https://acme.test/a\nVer [guía](gone.md)", "Ver <a href=x> y [guía](gone.md)", "Ver [uno]( x) y [guía](gone.md)"):
            with self.subTest(said):
                self.assertIn("broken link gone.md", self.errors(said))

    def test_a_long_text_with_almost_a_link_does_not_hold_the_check(self):
        for text in ("[a]: x ", "[a]: x (", "[", "[a", "]( ", "](" + " " * 50, "<a ", "<a href ", "- ", "> - ", "\n[a]: ", "\n- [a]: x (b", "\nLinks: [", "[a]: `"):
            with self.subTest(text):
                start = time.process_time()
                self.errors("[a]" + text * (40_000 // len(text)))
                self.assertLess(time.process_time() - start, 2, "looking for the links takes too long")


if __name__ == "__main__":
    unittest.main()
