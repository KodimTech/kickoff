"""python3 -m unittest discover -s tests"""
import contextlib
import hashlib
import importlib.util
import io
import re
import subprocess
import sys
import tempfile
import tracemalloc
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("breakdown_check", ROOT / "skills/breakdown/scripts/check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

MVP = ("---\nstatus: approved\napproved_on: 2026-12-17\ndecision: D4\n---\n# MVP — Pedidos\n\n"
       "## Scope\n\n| ID | Title | Disposition | Why | Depends on |\n| --- | --- | --- | --- | --- |\n"
       "| [H1](prd.md) | Ver el catálogo | In | Inicia el pedido | — |\n"
       "| [H2](prd.md) | Enviar un pedido | In | Entrega el resultado | H1 |\n"
       "| [H4](prd.md) | Pagar por adelantado | Next | No es lo que prueba el piloto | H2 |\n\n"
       "## Retired\n\n- H3 — dropped (D3): nadie lo pidió\n")
DOCS = {
    "product/prd.md": "---\nstatus: draft\n---\n# PRD — Pedidos\n\n## Requirements\n\n### Catálogo\n\n"
                      "**H1. El cliente ve los productos del día.**\n- AC1: ve nombre y precio\n"
                      "- AC2: un producto agotado se muestra como agotado\n\n### Pedido\n\n"
                      "**H2. El cliente envía un pedido.**\nRules: orders R1\n- AC1: recibe un número de pedido\n"
                      "- AC2: dropped (D3): lo reemplaza AC3\n- AC3: un pedido vacío no se envía\n\n"
                      "**H3. El cliente repite un pedido. — dropped (D3): nadie lo pidió**\n- AC1: repite el último\n\n"
                      "**H4. El cliente paga por adelantado.**\n- AC1: recibe un comprobante\n",
    "product/mvp.md": MVP,
    "domains/orders.md": "---\nstatus: draft\n---\n# Pedidos\n\n## Rules\n\n"
                         "### R1. Un pedido se cambia hasta 24 horas antes del retiro.\n\nApplies to: H2\n",
    "decisions/D3-drop-reorder.md": "---\nstatus: accepted\ndate: 2026-12-16\n---\n# D3. Drop reorder\n\nDecision: H3 dropped.\n",
    # SHA(<file>) becomes the digest of that file as written.
    "decisions/D4-approve-mvp-scope.md": "---\nstatus: accepted\ndate: 2026-12-17\npath: .kickoff/product/mvp.md\n"
                                         "sha256: SHA(product/mvp.md)\n---\n# D4. Approve the MVP scope\n\nDecision: In: H1, H2.\n",
    "planning/backlog.md": "---\nstatus: generated\nsource: D4\n---\n# Backlog — Pedidos\n\n"
                           "## E1. Recibir pedidos sin llamadas\n\nOutcome: el cliente pide sin llamar.\nStories: S1, S2, S3\n\n"
                           "### S1. Consultar el catálogo del día\n\nEpic: E1\n"
                           "Outcome: un cliente abre el catálogo y sabe qué puede pedir hoy.\nAcceptance:\n"
                           "- Con dos productos cargados: ve el nombre y el precio de cada uno.\n"
                           "- Producto agotado: aparece como agotado.\nCovers: H1 AC1, H1 AC2\n"
                           "Links: [H1](../product/prd.md#catálogo)\n\n"
                           "### S2. Enviar un pedido\n\nEpic: E1\n"
                           "Outcome: un cliente confirma su pedido y recibe un número.\nAcceptance:\n"
                           "- Pedido con un producto: se envía y muestra su número.\nCovers: H2 AC1, orders R1\n"
                           "Links: [H2](../product/prd.md#pedido) · [R1](../domains/orders.md)\n"
                           "Out of scope: el pago por adelantado.\nDepends on: S1 — entrega el producto elegido\n\n"
                           "### S3. Impedir un pedido vacío\n\nEpic: E1\n"
                           "Outcome: un cliente sin productos sabe por qué no puede enviar.\nAcceptance:\n"
                           "- Pedido vacío: no se envía e informa el motivo.\nCovers: H2 AC3\n"
                           "Links: [H2](../product/prd.md#pedido)\nDepends on: S2 — entrega el envío\n",
}
BACKLOG = DOCS["planning/backlog.md"]
FEATURE = {
    "features/recurring.md": "---\nstatus: approved\ndecision: D9\n---\n# F3. Pedidos recurrentes\n\nPausar un pedido semanal.\n",
    # Its digest is that of the file before D9 changed it.
    "decisions/D8-approve-recurring.md": "---\nstatus: accepted\ndate: 2026-12-18\npath: .kickoff/features/recurring.md\n"
                                         f"sha256: {'0' * 64}\n---\n# D8. Approve F3\n\nDecision: crear un pedido semanal.\n",
    "decisions/D9-pause-recurring.md": "---\nstatus: accepted\ndate: 2026-12-19\npath: .kickoff/features/recurring.md\n"
                                       "sha256: SHA(features/recurring.md)\n---\n# D9. Change F3\n\nDecision: pausar un pedido semanal.\n",
}
FEATURE_STORY = ("\n### S4. Pausar un pedido semanal\n\nEpic: E1\nOutcome: un cliente pausa su pedido y no se prepara.\n"
                 "Acceptance:\n- Pedido pausado: no se prepara esa semana.\nCovers: F3 / D9\n"
                 "Links: [F3](../features/recurring.md)\n")
MIXED = BACKLOG.replace("Stories: S1, S2, S3", "Stories: S1, S2, S3, S4") + FEATURE_STORY


def write(repo, changes):
    docs = {**DOCS, **changes}
    for name, text in docs.items():
        if text is None:
            continue
        for target in docs:
            if f"SHA({target})" in text:
                text = text.replace(f"SHA({target})", hashlib.sha256(docs[target].encode()).hexdigest())
        path = repo / name if name.startswith((".shipit/", "docs/")) else repo / ".kickoff" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class BreakdownCheckTest(unittest.TestCase):
    maxDiff = None

    def run_main(self, repo):
        """(output lines before `Errors:`, error messages), as the skill reads them."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main([str(repo)])
        lines = out.getvalue().splitlines()
        errs = [line[2:] for line in lines if line.startswith("- ")]
        self.assertIn(f"Errors: {len(errs)}", lines)
        self.assertEqual(code, 1 if errs else 0)
        return lines[:lines.index(f"Errors: {len(errs)}")], errs

    def run_check(self, **changes):
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), changes)
            return self.run_main(Path(tmp))

    def backlog(self, *swaps, text=BACKLOG, **changes):
        """run_check with replacements in the backlog; each must hit."""
        for old, new in swaps:
            self.assertIn(old, text)
            text = text.replace(old, new)
        return self.run_check(**{"planning/backlog.md": text, **changes})

    def test_complete_batch(self):
        self.assertEqual(self.run_check(), (["P4: met", "H1: S1", "H2: S2, S3", "Uncovered criteria: none"], []))

    # --- header and approval

    def test_generated_header_has_only_status_and_source(self):
        extra = "source: D4\nopen_findings: 0\ndecision: D7\n"
        self.assertEqual(self.backlog(("source: D4\n", extra))[1],
                         ["a generated batch carries only status and source, found: open_findings, decision"])
        # Later stages own those fields.
        for status in ("reviewed", "approved", "published"):
            with self.subTest(status):
                self.assertEqual(self.backlog(("source: D4\n", extra), ("status: generated", f"status: {status}"))[1], [])
        self.assertEqual(self.backlog(("source: D4\n", ""))[1], ["front matter has no source"])
        self.assertEqual(self.backlog(("status: generated", "status: done"))[1],
                         ["status 'done' is not one of: generated, reviewed, approved, published"])
        self.assertEqual(self.backlog(("status: generated\n", ""))[1],
                         ["status '' is not one of: generated, reviewed, approved, published"])

    def test_source_is_a_current_approval(self):
        d4 = DOCS["decisions/D4-approve-mvp-scope.md"]
        name = "decisions/D4-approve-mvp-scope.md"
        approved = hashlib.sha256(MVP.encode()).hexdigest()
        edited = {"product/mvp.md": MVP + "\nUna línea después de aprobar.\n", name: d4.replace("SHA(product/mvp.md)", approved)}
        cases = {
            "source D4 has no decision file": {name: None},
            "source D4 is proposed, not accepted": {name: d4.replace("status: accepted", "status: proposed")},
            "source D4 is superseded, not accepted": {name: d4.replace("status: accepted", "status: superseded")},
            "source D4 is stale: .kickoff/product/mvp.md changed after the approval": edited,
            "source D4 has no path and sha256: its approval cannot be verified":
                {name: d4.replace("path: .kickoff/product/mvp.md\nsha256: SHA(product/mvp.md)\n", "")},
            "source D4 has a pending replacement: D7":
                {"decisions/D7-revise.md": "---\nstatus: proposed\nsupersedes: D4\n---\n# D7. Revise\n\nDecision: H4 a In.\n"},
        }
        for message, changes in cases.items():
            with self.subTest(message):
                self.assertEqual(self.run_check(**changes)[1], [message])
        # Half an approval, or one whose file is gone, is reported too.
        for old, new, message in (
                ("path: .kickoff/product/mvp.md\n", "", "source D4 has no path and sha256: its approval cannot be verified"),
                ("sha256: SHA(product/mvp.md)\n", "", "source D4 has no path and sha256: its approval cannot be verified"),
                ("path: .kickoff/product/mvp.md", "path: .kickoff/product/gone.md",
                 "source D4 is stale: .kickoff/product/gone.md changed after the approval")):
            with self.subTest(old=old, new=new):
                self.assertIn(old, d4)
                self.assertEqual(self.run_check(**{name: d4.replace(old, new)})[1], [message])
        # A replacement of D40 is not one of D4.
        self.assertEqual(self.run_check(**{"decisions/D41-revise.md":
                                           "---\nstatus: proposed\nsupersedes: D40\n---\n# D41. Revise\n\nDecision: otra cosa.\n"})[1], [])
        # A rejected replacement changes nothing; a published batch keeps its decision as history.
        self.assertEqual(self.run_check(**{"decisions/D7-revise.md":
                                           "---\nstatus: rejected\nsupersedes: D4\n---\n# D7. Revise\n\nDecision: H4 a In.\n"})[1], [])
        self.assertEqual(self.backlog(("status: generated", "status: published"), **edited)[1], [])

    # --- coverage

    def test_p4_needs_a_live_story_for_each_included_requirement(self):
        out, errs = self.backlog(("Covers: H1 AC1, H1 AC2", "Covers: orders R1"))
        self.assertEqual(out, ["P4: missing — no story for H1", "H1: none", "H2: S2, S3",
                               "Uncovered criteria: H1 AC1, H1 AC2"])
        self.assertEqual(errs, [])
        # Every gap is named, in the order of Scope.
        h1, h2 = [row for row in MVP.splitlines(keepends=True) if row.startswith(("| [H1]", "| [H2]"))]
        out, _ = self.backlog(("Covers: H1 AC1, H1 AC2", "Covers: orders R1"), ("Covers: H2 AC1, orders R1", "Covers: orders R1"),
                              ("Covers: H2 AC3", "Covers: orders R1"), **{"product/mvp.md": MVP.replace(h1 + h2, h2 + h1)})
        self.assertEqual(out, ["P4: missing — no story for H2, H1", "H2: none", "H1: none",
                               "Uncovered criteria: H2 AC1, H2 AC3, H1 AC1, H1 AC2"])
        # H10 is not H1.
        out, errs = self.backlog(("Covers: H1 AC1, H1 AC2", "Covers: H10 AC1"), **{
            "product/prd.md": DOCS["product/prd.md"] + "\n**H10. El cliente filtra productos.**\n- AC1: filtra por tipo\n",
            "product/mvp.md": MVP.replace("| [H4]", "| [H10](prd.md) | Filtrar | In | Acorta el pedido | H1 |\n| [H4]")})
        self.assertEqual((out, errs), (["P4: missing — no story for H1", "H1: none", "H2: S2, S3", "H10: S1",
                                        "Uncovered criteria: H1 AC1, H1 AC2"], []))
        # A dropped story covers nothing.
        out, errs = self.backlog(("### S1. Consultar el catálogo del día", "### S1. Consultar el catálogo del día — dropped (D3): se retira"))
        self.assertEqual((out[0], errs), ("P4: missing — no story for H1", []))
        out, errs = self.run_check(**{"planning/backlog.md": None})
        self.assertEqual((out[0], errs), ("P4: missing — no backlog", []))

    def test_a_batch_with_only_its_header(self):
        # A generation cut right after the header has no epics and no stories yet.
        out, errs = self.run_check(**{"planning/backlog.md": BACKLOG.split("\n## ")[0] + "\n"})
        self.assertEqual((out[0], errs), ("P4: missing — no story for H1, H2", []))

    def test_uncovered_criteria_are_reported_apart_from_p4(self):
        # H2 AC2 was replaced: never listed as uncovered.
        expected = ["P4: met", "H1: S1", "H2: S2, S3", "Uncovered criteria: H1 AC2, H2 AC3"]
        swaps = [("Covers: H1 AC1, H1 AC2", "Covers: H1 AC1"), ("Covers: H2 AC3", "Covers: H2")]
        self.assertEqual(self.backlog(*swaps), (expected, []))
        # The PRD that `prd` writes is a document of record too.
        self.assertEqual(self.backlog(*swaps, ("../product/prd.md", "../../.shipit/product/prd.md"), **{
            "product/prd.md": None, ".shipit/product/prd.md": DOCS["product/prd.md"]}), (expected, []))

    def test_a_story_that_proves_no_criterion_does_not_cover_its_requirement(self):
        out, errs = self.backlog(("Covers: H1 AC1, H1 AC2", "Covers: H1"))
        self.assertEqual((out, errs), (["P4: missing — no criterion covered for H1", "H1: S1", "H2: S2, S3",
                                        "Uncovered criteria: H1 AC1, H1 AC2"], []))
        # Both gaps are named.
        out, _ = self.backlog(("Covers: H1 AC1, H1 AC2", "Covers: orders R1"), ("Covers: H2 AC1, orders R1", "Covers: H2, orders R1"),
                              ("Covers: H2 AC3", "Covers: H2"))
        self.assertEqual(out[0], "P4: missing — no story for H1; no criterion covered for H2")
        # A dropped criterion on a published story proves nothing that is active.
        out, _ = self.backlog(("Covers: H2 AC1, orders R1\n", "Covers: H2 AC2, orders R1\nTracker: LIN-2\n"), ("Covers: H2 AC3", "Covers: H2"))
        self.assertEqual(out[0], "P4: missing — no criterion covered for H2")
        # With no active criterion to prove, the story is enough.
        prd = DOCS["product/prd.md"].replace("- AC1: ve nombre y precio\n- AC2: un producto agotado se muestra como agotado\n", "")
        out, errs = self.backlog(("Covers: H1 AC1, H1 AC2", "Covers: H1"), **{"product/prd.md": prd})
        self.assertEqual((out[0], errs), ("P4: met", []))

    def test_excluded_work_is_an_error(self):
        # Naming R9 is not defining it.
        orders = DOCS["domains/orders.md"] + "\n### R90. Un pedido se paga al retirarlo.\n\nApplies to: H2\nExceptions: ver R9\n"
        for covers, message in {
            "H4 AC1": "S3 covers H4, which is Next in the MVP",
            "H3 AC1": "S3 covers H3, which is not in the MVP scope",
            "H2 AC2": "S3 covers H2 AC2, which is dropped",
            "H2 AC9": "S3 covers H2 AC9, which the PRD does not define",
            "orders R9": "S3 covers orders R9, which domains/orders.md does not define",
            "payments R1": "S3 covers payments R1, which domains/payments.md does not define",
            "AC3": "S3 Covers has 'AC3', which is not H<n>, H<n> AC<n>, <domain> R<n> or F<n> / D<n>",
            "R1": "S3 Covers has 'R1', which is not H<n>, H<n> AC<n>, <domain> R<n> or F<n> / D<n>",
            "F3": "S3 Covers has 'F3', which is not H<n>, H<n> AC<n>, <domain> R<n> or F<n> / D<n>",
            "H1 AC1 y AC2": "S3 Covers has 'H1 AC1 y AC2', which is not H<n>, H<n> AC<n>, <domain> R<n> or F<n> / D<n>",
        }.items():
            with self.subTest(covers):
                self.assertEqual(self.backlog(("Covers: H2 AC3", f"Covers: H2 AC3, {covers}"), **{"domains/orders.md": orders})[1],
                                 [message])
        self.assertEqual(self.backlog(("Covers: H2 AC3", "Covers: H2 AC3, H4"),
                                      **{"product/mvp.md": MVP.replace("| Next |", "| Later |")})[1],
                         ["S3 covers H4, which is Later in the MVP"])
        # The MVP still includes it, but the PRD retired it or never had it.
        self.assertEqual(self.run_check(**{"product/prd.md": DOCS["product/prd.md"].replace(
            "**H2. El cliente envía un pedido.**", "**H2. El cliente envía un pedido. — dropped (D3): nadie lo pidió**")})[1],
                         ["S2 covers H2 AC1, which is dropped", "S3 covers H2 AC3, which is dropped"])
        self.assertEqual(self.backlog(("Covers: H2 AC3", "Covers: H2 AC3, H9"), **{
            "product/mvp.md": MVP.replace("| [H4]", "| [H9](prd.md) | Avisar | In | Evita llamadas | H2 |\n| [H4]")})[1],
                         ["S3 covers H9, which the PRD does not define"])

    def test_feature_batch_is_covered_only_by_its_own_decision(self):
        # No MVP and no PRD: an approved feature is enough.
        alone = ("---\nstatus: generated\nsource: D9\n---\n# Backlog — Pedidos\n\n## E1. Pedidos recurrentes\n\n"
                 "Outcome: el cliente controla su pedido semanal.\nStories: S1\n" + FEATURE_STORY.replace("S4", "S1"))
        no_mvp = {**FEATURE, "product/mvp.md": None, "product/prd.md": None, "decisions/D4-approve-mvp-scope.md": None}
        out, errs = self.backlog(text=alone, **no_mvp)
        self.assertEqual((out[:2], errs), (["P4: met, if every approved change of F3 / D9 has a story (S1)", "F3 / D9: S1"], []))
        out, errs = self.backlog(("F3 / D9", "F3 / D8"), text=alone, **no_mvp)
        self.assertEqual((out[:2], errs), (["P4: missing — no story for D9", "F3 / D8: S1"], []))
        # With an MVP on file, neither approval answers for the other.
        out, errs = self.backlog(("source: D4", "source: D9"), **FEATURE)
        self.assertEqual((out[0], errs), ("P4: missing — no story for D9", []))
        out, errs = self.backlog(("source: D4", "source: D9"), ("Covers: H1 AC1, H1 AC2", "Covers: orders R1"), text=MIXED, **FEATURE)
        self.assertEqual((out[0], errs), ("P4: met, if every approved change of F3 / D9 has a story (S4)", []))
        out, errs = self.backlog(("source: D4", "source: D9"), ("Covers: H1 AC1, H1 AC2", "Covers: H1"), text=MIXED, **FEATURE)
        self.assertEqual((out[0], errs), ("P4: met, if every approved change of F3 / D9 has a story (S4)", []))
        # Neither does an adopted MVP; and with no MVP there is no scope to be out of.
        for mvp in ({"docs/mvp.md": "# v1\n\n- H1, H2\n",
                     "config.json": '{"version": 1, "sources": [{"path": "docs/mvp.md", "covers": "mvp"}]}'}, {}):
            with self.subTest(mvp=mvp):
                out, errs = self.backlog(("source: D4", "source: D9"), text=MIXED, **{**no_mvp, "product/prd.md": DOCS["product/prd.md"], **mvp})
                self.assertEqual((out[0], errs), ("P4: met, if every approved change of F3 / D9 has a story (S4)", []))

    def test_mixed_batch_keeps_each_approval(self):
        out, errs = self.backlog(text=MIXED, **FEATURE)
        self.assertEqual((out, errs), (["P4: met, if every approved change of F3 / D9 has a story (S4)", "H1: S1", "H2: S2, S3",
                                        "F3 / D9: S4", "Uncovered criteria: none"], []))
        # A covered feature does not hide a gap of the MVP.
        for covers, p4 in (("orders R1", "P4: missing — no story for H1"), ("H1", "P4: missing — no criterion covered for H1")):
            with self.subTest(covers):
                out, errs = self.backlog(("Covers: H1 AC1, H1 AC2", f"Covers: {covers}"), text=MIXED, **FEATURE)
                self.assertEqual((out[0], errs), (p4, []))
        # Each decision of the same feature is answered for apart.
        self.assertEqual(self.backlog(("Covers: F3 / D9", "Covers: F3 / D8, F3 / D9"), text=MIXED, **FEATURE), ([
            "P4: met, if every approved change of F3 / D8 has a story (S4); F3 / D9 has a story (S4)", "H1: S1", "H2: S2, S3",
            "F3 / D8: S4", "F3 / D9: S4", "Uncovered criteria: none"], []))
        proposed = FEATURE["decisions/D9-pause-recurring.md"].replace("status: accepted", "status: proposed")
        self.assertEqual(self.backlog(text=MIXED, **{**FEATURE, "decisions/D9-pause-recurring.md": proposed})[1],
                         ["S4 F3 / D9 is proposed, not accepted"])
        # Being published does not make a proposal an approval.
        self.assertEqual(self.backlog(("Covers: F3 / D9", "Tracker: LIN-150\nCovers: F3 / D9"), text=MIXED,
                                      **{**FEATURE, "decisions/D9-pause-recurring.md": proposed})[1],
                         ["S4 F3 / D9 is proposed, not accepted"])
        # Published work keeps the decision it was built for, even once superseded; new work may not start from it.
        superseded = {**FEATURE, "decisions/D9-pause-recurring.md": proposed.replace("status: proposed", "status: superseded")}
        self.assertEqual(self.backlog(("Covers: F3 / D9", "Tracker: LIN-150\nCovers: F3 / D9"), text=MIXED, **superseded)[1], [])
        self.assertEqual(self.backlog(text=MIXED, **superseded)[1], ["S4 F3 / D9 is superseded, not accepted"])

    def test_an_unpublished_feature_story_needs_a_current_approval(self):
        name, approval = "decisions/D9-pause-recurring.md", "path: .kickoff/features/recurring.md\nsha256: SHA(features/recurring.md)\n"
        d9 = FEATURE[name]
        self.assertIn(approval, d9)
        stale = {name: d9.replace("SHA(features/recurring.md)", "0" * 64)}
        changed = "is stale: .kickoff/features/recurring.md changed after the approval"
        published = ("Covers: F3 / D9", "Tracker: LIN-150\nCovers: F3 / D9")
        for problem, changes in {
            changed: stale,
            "has no path and sha256: its approval cannot be verified": {name: d9.replace(approval, "")},
            "has a pending replacement: D10":
                {"decisions/D10-revise.md": "---\nstatus: proposed\nsupersedes: D9\n---\n# D10. Revise F3\n\nDecision: no pausar.\n"},
        }.items():
            with self.subTest(problem):
                self.assertEqual(self.backlog(text=MIXED, **{**FEATURE, **changes})[1], [f"S4 F3 / D9 {problem}"])
                # Published work keeps the decision it was built for.
                self.assertEqual(self.backlog(published, text=MIXED, **{**FEATURE, **changes})[1], [])
        # The approval of `source` is reported once, by its own name.
        self.assertEqual(self.backlog(("source: D4", "source: D9"), text=MIXED, **{**FEATURE, **stale})[1], [f"source D9 {changed}"])
        # A later approval of the same file renews the earlier ones, D10 after D9 too; a proposal or another file does not.
        d10 = d9.replace("status: accepted", "status: {}").replace("# D9.", "# D10.")
        on_mvp = d10.format("accepted").replace("features/recurring.md", "product/mvp.md")
        for case, cited, changes, errors in (
                ("D9 renews D8", "D8", {}, []),
                ("D10 renews D9", "D9", {**stale, "decisions/D10-skip.md": d10.format("accepted")}, []),
                ("D10 is proposed", "D9", {**stale, "decisions/D10-skip.md": d10.format("proposed")}, [f"S4 F3 / D9 {changed}"]),
                ("D10 approves the MVP", "D9", {**stale, "decisions/D10-mvp.md": on_mvp}, [f"S4 F3 / D9 {changed}"]),
                ("D9 is stale too", "D8", stale, [f"S4 F3 / D8 {changed}"]),
                # The file is current, but what D8 approved is being replaced.
                ("D10 would replace D8", "D8",
                 {"decisions/D10-revise.md": "---\nstatus: proposed\nsupersedes: D8\n---\n# D10. Revise F3\n\nDecision: cada quince días.\n"},
                 ["S4 F3 / D8 has a pending replacement: D10"])):
            with self.subTest(case):
                self.assertEqual(self.backlog(("Covers: F3 / D9", f"Covers: F3 / {cited}"), text=MIXED, **{**FEATURE, **changes})[1], errors)
        # S4 cites D8 and D9 is what approves the file today: a proposal to replace D9 holds S4 back too, and is named once.
        pending = ["S4 F3 / D8 has a pending replacement: D10"]
        for status, supersedes, tracker, errors in (("proposed", "D9", "", pending), ("proposed", "D8, D9", "", pending),
                                                    ("rejected", "D9", "", []), ("proposed", "D9", "Tracker: LIN-150\n", [])):
            with self.subTest(status=status, supersedes=supersedes, tracker=tracker):
                revise = f"---\nstatus: {status}\nsupersedes: {supersedes}\n---\n# D10. Revise F3\n\nDecision: no pausar.\n"
                self.assertEqual(self.backlog(("Covers: F3 / D9", f"{tracker}Covers: F3 / D8"), text=MIXED,
                                              **{**FEATURE, "decisions/D10-revise.md": revise})[1], errors)

    def test_a_reapproved_feature_keeps_its_published_stories(self):
        # D9 approves again what D8 did: S4 is published and still cites D8.
        story = ("Covers: F3 / D9", "Tracker: LIN-150\nCovers: F3 / D8")
        batch = [("status: generated", "status: published"), ("source: D4", "source: D9"), story]
        entry = "- Source: D8 · Decision: D7 · Items: S4 (LIN-150) · Re-approved: F3 / D8 → D9\n"
        line = f"\n## Published batches\n\n{entry}"
        met = "P4: met, if every approved change of F3 / {} has a story (S4)"
        out, errs = self.backlog(*batch, text=MIXED + line, **FEATURE)
        self.assertEqual((out[0], errs), (met.format("D9"), []))
        # In a mixed batch `source` stays the approval of the MVP.
        self.assertEqual(self.backlog(batch[0], story, text=MIXED + line, **FEATURE), ([
            "P4: met, if every approved change of F3 / D8 has a story (S4); F3 / D9 has a story (S4)", "H1: S1", "H2: S2, S3",
            "F3 / D8: S4", "F3 / D9: S4", "Uncovered criteria: none"], []))
        # Only that line says that nothing changed, for its feature, once the decision is accepted and for published work.
        d9 = "decisions/D9-pause-recurring.md"
        proposed, rejected = ({d9: FEATURE[d9].replace("status: accepted", f"status: {status}")} for status in ("proposed", "rejected"))
        for case, tail, swaps, changes in (
                ("no line", "", batch, {}),
                ("in another section", f"\n## Changes\n\n{entry}", batch, {}),
                ("after the section", f"\n## Published batches\n\n- Source: D8\n\n## Changes\n\n{entry}", batch, {}),
                ("another feature", line.replace("F3 / D8", "F4 / D8"), batch, {}),
                ("D9 is proposed", line, batch, proposed),
                ("D9 is rejected", line, batch, rejected),
                ("S4 is not published", line, [*batch[:2], ("Covers: F3 / D9", "Covers: F3 / D8")], {})):
            with self.subTest(case):
                out, errs = self.backlog(*swaps, text=MIXED + tail, **{**FEATURE, **changes})
                self.assertEqual((out[0], errs), ("P4: missing — no story for D9", []))
        # A decision with no file covers nothing in a mixed batch either.
        out, errs = self.backlog(batch[0], story, text=MIXED + line, **{**FEATURE, d9: None})
        self.assertEqual((out[0], errs), (met.format("D8"), []))
        # A second re-approval follows the first, which by then is superseded; alone, it says nothing of D8.
        d10 = {d9: FEATURE[d9].replace("status: accepted", "status: superseded"),
               "decisions/D10-approve-recurring.md": FEATURE[d9].replace("---\n# D9.", "supersedes: D9\n---\n# D10.")}
        for pairs, p4 in (("F3 / D8 → D9, F3 / D9 → D10", met.format("D10")), ("F3 / D9 → D10", "P4: missing — no story for D10")):
            with self.subTest(pairs):
                out, errs = self.backlog(batch[0], ("source: D4", "source: D10"), story,
                                         text=MIXED + line.replace("F3 / D8 → D9", pairs), **{**FEATURE, **d10})
                self.assertEqual((out[0], errs), (p4, []))

    def test_adopted_documents_are_left_to_the_skill(self):
        adopted = '{"version": 1, "sources": [{"path": "%s", "covers": "%s"}]}'
        for native in (None, BACKLOG.replace("status: generated", "status: done")):
            with self.subTest(native=bool(native)):
                out, errs = self.run_check(**{"planning/backlog.md": native, ".shipit/backlog.md": "# Backlog\n\n- US-12 Ver catálogo (LIN-142)\n",
                                              "config.json": adopted % (".shipit/backlog.md", "backlog")})
                self.assertEqual((out[0], errs), ("P4: not checked — .shipit/backlog.md is adopted", []))
        # Adopted and gone is not "no backlog yet", and a native one does not take its place.
        for native in (None, BACKLOG):
            with self.subTest("adopted backlog is gone", native=bool(native)):
                out, errs = self.run_check(**{"planning/backlog.md": native, "config.json": adopted % ("docs/gone.md", "backlog")})
                self.assertEqual((out[0], errs), ("P4: missing — docs/gone.md is adopted and does not exist",
                                                  ["adopted backlog docs/gone.md does not exist"]))
        # A folder can be the adopted backlog.
        out, errs = self.run_check(**{"docs/backlog/ep-1.md": "# EP-1\n", "config.json": adopted % ("docs/backlog", "backlog")})
        self.assertEqual((out[0], errs), ("P4: not checked — docs/backlog is adopted", []))
        out, errs = self.run_check(**{"docs/mvp.md": "# v1\n\n- H1, H2\n", "product/mvp.md": None,
                                      "decisions/D4-approve-mvp-scope.md": DOCS["decisions/D4-approve-mvp-scope.md"].replace(
                                          ".kickoff/product/mvp.md", "docs/mvp.md").replace("product/mvp.md", "docs/mvp.md"),
                                      "config.json": adopted % ("docs/mvp.md", "mvp")})
        self.assertEqual((out[0], errs), ("P4: not checked — docs/mvp.md is adopted", []))
        out, errs = self.backlog(("../product/prd.md#catálogo", "../../docs/prd.md"), ("../product/prd.md#pedido", "../../docs/prd.md"), **{
            "docs/prd.md": "# PRD\n\nH1: catálogo. H2: pedido.\n", "product/prd.md": None,
            "config.json": adopted % ("docs/prd.md", "prd")})
        self.assertEqual((out[0], out[-1], errs), ("P4: met", "Uncovered criteria: not checked — docs/prd.md is adopted", []))
        # A native PRD left behind does not count once another is adopted.
        out, errs = self.backlog(("Covers: H2 AC3", "Covers: H2 AC9"), **{
            "docs/prd.md": "# PRD\n\nH1: catálogo. H2: pedido.\n", "config.json": adopted % ("docs/prd.md", "prd")})
        self.assertEqual((out[-1], errs), ("Uncovered criteria: not checked — docs/prd.md is adopted", []))

    # --- items

    def test_story_stands_alone(self):
        for old, message in {
            "Epic: E1\nOutcome: un cliente sin productos": "S3 has no Epic",
            "Outcome: un cliente sin productos sabe por qué no puede enviar.\n": "S3 has no Outcome",
            "- Pedido vacío: no se envía e informa el motivo.\n": "S3 has no Acceptance",
            "Covers: H2 AC3\n": "S3 has no Covers",
            "Links: [H2](../product/prd.md#pedido)\nDepends on: S2": "S3 has no Links",
        }.items():
            keep = {"S3 has no Epic": "Outcome: un cliente sin productos", "S3 has no Links": "Depends on: S2"}.get(message, "")
            with self.subTest(message):
                self.assertEqual(self.backlog((old, keep))[1], [message])

    def test_links_open(self):
        for link in ("../product/gone.md", "../product/prd.md#pagos", "#e9-otra-épica"):
            with self.subTest(link):
                self.assertEqual(self.backlog(("../product/prd.md#catálogo", link))[1], [f"broken link {link}"])
        for link in ("https://example.com/x#y", "#e1-recibir-pedidos-sin-llamadas"):
            with self.subTest(link):
                self.assertEqual(self.backlog(("../product/prd.md#catálogo", link))[1], [])
        # Between < and > a target may have spaces and parentheses; without them it ends at the first space.
        docs = {"docs/Customer requirements.md": "# Requisitos\n\n## Catálogo\n", "docs/a(b).md": "# A\n"}
        for link in ("<../../docs/Customer requirements.md>", "<../../docs/Customer requirements.md#catálogo>",
                     "<../../docs/a(b).md>) > [R1](<../domains/orders.md>", '../product/prd.md#catálogo "El catálogo"'):
            with self.subTest(link):
                self.assertEqual(self.backlog(("../product/prd.md#catálogo", link), **docs)[1], [])
        # One that never closes is broken, even when the rest is a good target.
        self.assertEqual(self.backlog(("../product/prd.md#catálogo", "<../product/prd.md#catálogo"))[1],
                         ["broken link <../product/prd.md#catálogo"])
        for link in ("../../docs/Customer notes.md", "../../docs/Customer requirements.md#pagos"):
            with self.subTest(link):
                self.assertEqual(self.backlog(("../product/prd.md#catálogo", f"<{link}>"), **docs)[1], [f"broken link {link}"])

    def test_unclosed_links_on_one_line_do_not_hang_the_check(self):
        # 512 KB of links that never close. Looking for each `>` to the end of the line takes minutes; a check that
        # works takes about a second, so the limit only stops one that hangs.
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), {"planning/backlog.md": BACKLOG + "Out of scope: " + "](< " * 131072 + "\n"})
            run = subprocess.run([sys.executable, check.__file__, tmp], capture_output=True, encoding="utf-8", timeout=20)
        self.assertEqual((run.stdout.splitlines()[:1], run.returncode), (["P4: met"], 1), run.stderr)

    def test_ids_and_epic_membership(self):
        self.assertIn("S2 is defined twice", self.backlog(("### S3.", "### S2."))[1])
        self.assertEqual(self.backlog(("### S3.", "### S4."), ("S1, S2, S3", "S1, S2, S4"))[1],
                         ["S3 is missing: IDs are never deleted, renumbered or reused"])
        self.assertEqual(self.backlog(("## E1.", "## E2."), ("Epic: E1", "Epic: E2"))[1],
                         ["E1 is missing: IDs are never deleted, renumbered or reused"])
        self.assertEqual(self.backlog(text=BACKLOG + "\n## E1. Avisar al cliente\n\nOutcome: el cliente sabe el estado.\n"
                                                     "Stories: S1, S2, S3\n")[1], ["E1 is defined twice"])
        self.assertEqual(self.backlog(("Stories: S1, S2, S3", "Stories: S1, S2"))[1], ["S3 is not listed in E1"])
        self.assertEqual(self.backlog(("Stories: S1, S2, S3", "Stories: S1, S2, S3, S9"))[1],
                         ["E1 lists S9, which does not exist"])
        self.assertEqual(self.backlog(("Epic: E1\nOutcome: un cliente sin", "Epic: E7\nOutcome: un cliente sin"),
                                      ("S1, S2, S3", "S1, S2"))[1], ["S3 names E7, which does not exist"])
        # An epic named without its ID is no epic, whether or not one lists the story.
        for members in ("S1, S2", "S1, S2, S3"):
            with self.subTest(members):
                self.assertEqual(self.backlog(("Epic: E1\nOutcome: un cliente sin", "Epic: Recibir pedidos\nOutcome: un cliente sin"),
                                              ("S1, S2, S3", members))[1], ["S3 has no Epic"])

    def test_a_huge_id_reports_only_the_first_missing_ones(self):
        def missing(kind, first):
            return [f"{kind}{n} is missing: IDs are never deleted, renumbered or reused" for n in range(first, first + 20)]
        # S3 to S23 are missing: one more than the limit. The count goes first: it fails before the huge ID runs.
        errs = self.backlog(("S1, S2, S3", "S1, S2, S24"), ("### S3.", "### S24."))[1]
        self.assertEqual(len(errs), 20)
        self.assertEqual(errs, missing("S", 3))
        # Epics and stories have 20 each. Printing few is not enough if every number is still built: a million of them
        # take over 40 MB. It is counted, not timed, and small enough to fail without harm.
        huge = (("E1", "E1000000"), ("S1, S2, S3", "S1, S2, S1000000"), ("### S3.", "### S1000000."))
        self.addCleanup(tracemalloc.stop)
        tracemalloc.start()
        errs = self.backlog(*huge)[1]
        peak = tracemalloc.get_traced_memory()[1]
        self.assertEqual(errs, missing("E", 1) + missing("S", 3))
        self.assertLess(peak, 10_000_000, "the check builds every number up to the highest ID")

    def test_ids_from_ten_on(self):
        def tens(text):
            return re.sub(r"\b(H|AC|R|F|D)(\d)\b", r"\g<1>1\2", text)
        gone = "\n### S{}. Repetir un pedido — dropped (D13): nadie lo pidió\n"
        text = (tens(MIXED).replace("Stories: S1, S2, S3, S4", "Stories: S1, S2, S3, S4, S10") + "".join(map(gone.format, range(5, 10)))
                + "\n### S10. Avisar el número\n\nEpic: E1\nOutcome: un cliente recibe su número por mensaje.\nAcceptance:\n"
                  "- Pedido enviado: llega el número.\nCovers: H12 AC11\nLinks: [H12](../product/prd.md#pedido)\n"
                + gone.format(11) + "\nLinks: [H13](gone.md)\n")
        docs = {**dict.fromkeys(DOCS), **{tens(name): tens(doc) for name, doc in {**DOCS, **FEATURE}.items()}}
        del docs["planning/backlog.md"]  # `text` replaces it
        self.assertEqual(self.backlog(text=text, **docs), ([
            "P4: met, if every approved change of F13 / D19 has a story (S4)", "H11: S1", "H12: S2, S3, S10", "F13 / D19: S4",
            "Uncovered criteria: none"], []))
        # S4 published for D18, which D19 approves again.
        self.assertEqual(self.backlog(
            ("Covers: F13 / D19", "Tracker: LIN-150\nCovers: F13 / D18"),
            text=text + "\n## Published batches\n\n- Source: D18 · Decision: D17 · Items: S4 (LIN-150) · Re-approved: F13 / D18 → D19\n", **docs), ([
                "P4: met, if every approved change of F13 / D18 has a story (S4); F13 / D19 has a story (S4)", "H11: S1", "H12: S2, S3, S10",
                "F13 / D18: S4", "F13 / D19: S4", "Uncovered criteria: none"], []))
        for name, old, new, errors in (
                ("product/prd.md", "- AC13: un", "- AC13: dropped (D13): un", ["S3 covers H12 AC13, which is dropped"]),
                ("domains/orders.md", "antes del retiro.", "antes del retiro. — dropped (D13): sin plazo",
                 ["S2 covers orders R11, which is dropped"]),
                ("product/prd.md", "envía un pedido.**", "envía un pedido. — dropped (D13): nadie lo pidió**",
                 ["S2 covers H12 AC11, which is dropped", "S3 covers H12 AC13, which is dropped", "S10 covers H12 AC11, which is dropped"])):
            with self.subTest(new):
                self.assertIn(old, docs[name])
                self.assertEqual(self.backlog(text=text, **{**docs, name: docs[name].replace(old, new)})[1], errors)

    def test_dropped_and_published_items_keep_their_history(self):
        for mark in ("— dropped", "— dropped (D3)", "— dropped (D3):", "— dropped: nadie lo pidió"):
            with self.subTest(mark):
                self.assertEqual(self.backlog(("### S3. Impedir un pedido vacío", f"### S3. Impedir un pedido vacío {mark}"))[1],
                                 ["S3 is dropped without a decision and a reason"])
        self.assertEqual(self.backlog(text=BACKLOG + "\n## E2. Avisar al cliente — dropped\n")[1],
                         ["E2 is dropped without a decision and a reason"])
        # Dropped work keeps its old reference; it no longer needs to be in scope.
        self.assertEqual(self.backlog(("### S3. Impedir un pedido vacío", "### S3. Impedir un pedido vacío — dropped (D3): se retira"),
                                      ("Covers: H2 AC3", "Tracker: LIN-142\nCovers: H4 AC1"))[1], [])
        # A published story keeps the criterion or rule it was built for; one with no reference is not published.
        self.assertEqual(self.backlog(("Covers: H2 AC3", "Tracker: LIN-142\nCovers: H2 AC2"))[1], [])
        self.assertEqual(self.backlog(("Covers: H2 AC1, orders R1", "Tracker: LIN-141\nCovers: H2 AC1, orders R1"), **{
            "domains/orders.md": DOCS["domains/orders.md"].replace("antes del retiro.", "antes del retiro. — dropped (D3): sin plazo")})[1], [])
        self.assertEqual(self.backlog(("Covers: H2 AC3", "Tracker:\nCovers: H2 AC2"))[1], ["S3 covers H2 AC2, which is dropped"])
        # A criterion that never existed is no history.
        self.assertEqual(self.backlog(("Covers: H2 AC3", "Tracker: LIN-142\nCovers: H2 AC9"))[1],
                         ["S3 covers H2 AC9, which the PRD does not define"])
        # Its broken link is still named, for the skill to warn about, and coverage stands.
        out, errs = self.backlog(("status: generated", "status: published"),
                                 ("Links: [H1](../product/prd.md#catálogo)", "Tracker: LIN-141\nLinks: [H1](../product/prd.md#menú)"))
        self.assertEqual((out[0], errs), ("P4: met", ["broken link ../product/prd.md#menú"]))
        # Being published does not keep excluded scope alive: it is dropped by a decision.
        self.assertEqual(self.backlog(("Covers: H2 AC3", "Tracker: LIN-142\nCovers: H4 AC1"))[1],
                         ["S3 covers H4, which is Next in the MVP"])

    # --- dependencies

    def test_unknown_and_self_dependency(self):
        self.assertEqual(self.backlog(("Depends on: S2 —", "Depends on: S2, S9 —"))[1], ["S3 depends on S9, which does not exist"])
        self.assertEqual(self.backlog(("Depends on: S2 —", "Depends on: S3 —"))[1], ["S3 depends on itself"])
        # What a dependency delivers may name other stories.
        self.assertEqual(self.backlog(("Depends on: S1 — entrega el producto elegido",
                                       "Depends on: S1 — entrega el producto que S3 y S9 usan"))[1], [])

    def test_cycle_shows_its_chain(self):
        self.assertEqual(self.backlog(("Links: [H1](../product/prd.md#catálogo)\n",
                                       "Links: [H1](../product/prd.md#catálogo)\nDepends on: S3 — entrega el aviso\n"))[1],
                         ["dependency cycle: S1 → S3 → S2 → S1"])
        # However many stories it goes through.
        self.assertEqual(self.backlog(("Links: [H1](../product/prd.md#catálogo)\n",
                                       "Links: [H1](../product/prd.md#catálogo)\nDepends on: S4 — entrega la pausa\n"),
                                      ("Links: [F3](../features/recurring.md)\n",
                                       "Links: [F3](../features/recurring.md)\nDepends on: S3 — entrega el aviso\n"),
                                      text=MIXED, **FEATURE)[1], ["dependency cycle: S1 → S4 → S3 → S2 → S1"])
        # Two paths to the same story are not a cycle.
        self.assertEqual(self.backlog(("Depends on: S2 —", "Depends on: S1, S2 —"))[1], [])

    def test_interdependent_stories_do_not_multiply_cycles(self):
        def interdependent(count):
            """A backlog where every story depends on all the others."""
            numbers = range(1, count + 1)
            text = BACKLOG[:BACKLOG.index("### S1.")].replace("S1, S2, S3", ", ".join(f"S{n}" for n in numbers))
            return text + "".join(
                f"### S{n}. Paso {n}\n\nEpic: E1\nOutcome: un cliente termina el paso {n}.\nAcceptance:\n- Paso {n}: termina.\n"
                f"Covers: H1 AC1\nLinks: [H1](../product/prd.md#catálogo)\n"
                f"Depends on: {', '.join(f'S{d}' for d in numbers if d != n)} — su resultado\n\n" for n in numbers)
        # 8 stories have 16064 possible cycles; the shortest one for each closing dependency is a pair. The
        # count goes first: it fails fast, before the larger backlog runs, and a diff of thousands does not end.
        errs = self.backlog(text=interdependent(8))[1]
        self.assertEqual(len(errs), 28)
        self.assertEqual(errs, [f"dependency cycle: S{a} → S{b} → S{a}" for a in range(1, 9) for b in range(a + 1, 9)])
        # Printing few cycles is not enough if all of them are still walked: 30 stories never end. The limit only
        # stops a check that hangs; one that works takes well under a second.
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), {"planning/backlog.md": interdependent(30)})
            run = subprocess.run([sys.executable, check.__file__, tmp], capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual((run.stdout.count("- dependency cycle: "), run.returncode), (435, 1), run.stderr)

    def test_second_run_changes_nothing(self):
        def tree(repo):
            return {str(p.relative_to(repo)): p.read_bytes() for p in repo.rglob("*") if p.is_file()}
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            write(repo, {**FEATURE, "planning/backlog.md": MIXED.replace("Covers: H2 AC3", "Covers: H4 AC1")})
            before, first = tree(repo), self.run_main(repo)
            self.assertEqual(self.run_main(repo), first)
            self.assertEqual(tree(repo), before)

    def test_runs_as_a_command(self):
        # No argument means the current directory; the exit code tells errors apart.
        for covers, code in (("H2 AC3", 0), ("H4 AC1", 1)):
            with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as elsewhere:
                write(Path(repo), {"planning/backlog.md": BACKLOG.replace("Covers: H2 AC3", f"Covers: {covers}")})
                for args, cwd in (([], repo), ([repo], elsewhere)):
                    with self.subTest(covers=covers, args=args):
                        run = subprocess.run([sys.executable, check.__file__, *args], cwd=cwd, capture_output=True, encoding="utf-8")
                        self.assertEqual((run.stdout.splitlines()[0], run.returncode), ("P4: met", code), run.stderr)


if __name__ == "__main__":
    unittest.main()
