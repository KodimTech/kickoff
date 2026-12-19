"""python3 -m unittest discover -s tests"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check", ROOT / "skills/discovery/scripts/check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

DOCS = {
    "README.md": "Product knowledge: [vision](product/vision.md) · [users](product/users.md) · "
                 "[hypotheses](research/hypotheses.md) · [evidence](research/evidence.md) · "
                 "[validation](research/validation.md)\n",
    "product/vision.md": "---\nstatus: draft\n---\n# Pedidos\n\nAsistente para restaurantes.\n\n"
                         "## Problema\n\nLos dueños pierden pedidos por responder tarde (HYP1, EV1).\n\n"
                         "Today: revisan el teléfono entre mesas.\n",
    "product/users.md": "---\nstatus: draft\n---\n# Usuarios\n\n## SEG1. Restaurantes independientes (primary)\n\n"
                        "Roles: user cajero · buyer dueño\n\n## SEG2. Panaderías (secondary)\n",
    "research/hypotheses.md": "# Hipótesis\n\n## HYP1. Los dueños pierden pedidos por responder tarde.\n\n"
                              "Category: desirability · Segment: SEG1\n"
                              "Impact: high · Uncertainty: high · Status: open\nBasis: founder statement\n"
                              "Validate: preguntar a cinco dueños por su último viernes\n\n"
                              "## HYP2. Los dueños pagarían 49 USD al mes.\n\n"
                              "Category: viability · Segment: SEG1\n"
                              "Impact: high · Uncertainty: high · Status: open\nBasis: founder statement\n"
                              "Validate: EXP1\n",
    "research/evidence.md": "# Evidencia\n\n## EV1. Viernes en un restaurante familiar — 2026-12-12\n\n"
                            "Type: founder · Segment: SEG1\nObservations:\n- dos pedidos perdidos\n",
    "research/validation.md": "# Validación\n\n## Assessment — 2026-12-17\n\n"
                              "Evidence strength: none — solo la observación del fundador\n"
                              "Critical hypotheses: HYP1, HYP2\n"
                              "Ready for significant investment: no — validar HYP1 y HYP2\n"
                              "Recommendation: Validate critical assumptions — sin evidencia de clientes. The owner decides.\n\n"
                              "## EXP1. Compromiso de compra — tests HYP2\n\nStatus: proposed\n"
                              "Pass if: 3 de 5 firman. Fail if: ninguno firma.\n",
}


class CheckTest(unittest.TestCase):
    def run_check(self, deep=False, **changes):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            for name, text in {**DOCS, **changes}.items():
                if text is None:
                    continue
                path = repo / name if name.startswith(".shipit/") else repo / ".kickoff" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            return check.check(repo, deep)

    def test_valid_documents(self):
        p1, strength, errs = self.run_check()
        self.assertEqual((p1, strength, errs), ("P1: met", "none", []))

    def test_errors_seen_in_evals(self):
        hyps = DOCS["research/hypotheses.md"]
        *_, errs = self.run_check(deep=True, **{
            "research/hypotheses.md": hyps.replace("Basis: founder statement\nValidate: EXP1",
                                                   "Basis: founder's intended price\nValidate: ask").replace(
                "## HYP2", "## HYP3"),
            "research/validation.md": DOCS["research/validation.md"].replace("tests HYP2", "tests HYP3"),
            "research/evidence.md": DOCS["research/evidence.md"] + "Source: owner (owner@example.org)\n",
        })
        text = "\n".join(errs)
        self.assertIn("HYP2 missing", text)
        self.assertIn("HYP2 is referenced but not defined", text)
        self.assertIn("Basis \"founder's intended price\"", text)
        self.assertIn("contact detail", text)
        # Prose heuristics: Spanish TODO is not a placeholder; an e-mail outside evidence.md is not a contact.
        vision = DOCS["product/vision.md"] + "\nTODO el equipo usa soporte@competidor.com.\n"
        self.assertEqual(self.run_check(**{"product/vision.md": vision})[2], [])

    def test_deep_needs_an_exp_per_critical_hypothesis(self):
        *_, errs = self.run_check(deep=True, **{"research/validation.md": DOCS["research/validation.md"].split("## EXP1")[0]})
        self.assertIn("research/hypotheses.md: HYP2 is critical and no EXP tests it (deep)", errs)

    def test_deep_validate_must_name_an_exp_that_tests_the_hypothesis(self):
        hyps = DOCS["research/hypotheses.md"].replace("Validate: preguntar a cinco dueños por su último viernes",
                                                      "Validate: EXP1")
        *_, errs = self.run_check(deep=True, **{"research/hypotheses.md": hyps})
        self.assertIn("research/hypotheses.md: HYP1 is critical and no EXP tests it (deep)", errs)
        validation = DOCS["research/validation.md"].replace("tests HYP2", "tests HYP1, HYP2")
        *_, errs = self.run_check(deep=True, **{"research/validation.md": validation})
        self.assertIn("research/hypotheses.md: HYP1 is critical and no EXP tests it (deep)", errs)

    def test_ready_for_investment_needs_strong_evidence(self):
        validation = DOCS["research/validation.md"].replace("investment: no — validar HYP1 y HYP2", "investment: yes")
        *_, errs = self.run_check(**{"research/validation.md": validation})
        self.assertEqual(errs, ["research/validation.md: Ready for significant investment is yes "
                                "and the evidence is 'none', not strong"])

    def test_primary_problem_reference_on_a_wrapped_line(self):
        vision = DOCS["product/vision.md"].replace(
            "Los dueños pierden pedidos por responder tarde (HYP1, EV1).",
            "**Primary.** Los dueños pierden pedidos\npor responder tarde (HYP1, EV1).")
        self.assertEqual(self.run_check(**{"product/vision.md": vision})[0], "P1: met")

    def test_p1_missing_and_open_questions(self):
        p1, *_ = self.run_check(**{"product/users.md": "---\nstatus: draft\n---\n# Usuarios\n\n## SEG1. Restaurantes\n"})
        self.assertTrue(p1.startswith("P1: missing — a primary segment"))
        vision = DOCS["product/vision.md"] + "\n## Preguntas abiertas\n\n| Pregunta | Dueño | Fecha |\n| --- | --- | --- |\n| ¿Quién paga? | Fundador | — |\n"
        p1, *_ = self.run_check(**{"product/vision.md": vision})
        self.assertTrue(p1.startswith("P1: met, unless"))

    def test_strength_follows_evidence_types(self):
        _, strength, errs = self.run_check(**{"research/evidence.md": DOCS["research/evidence.md"].replace("Type: founder", "Type: interview")})
        self.assertEqual(strength, "limited")
        self.assertIn("research/validation.md: Evidence strength 'none', the evidence entries support 'limited'", errs)


    def test_conflict_anywhere_in_the_problem_section_keeps_p1_open(self):
        # Problem section of the saved d6 run (kickoff-terra.LVidFV): the mark sat in its own paragraph.
        d6 = ("---\nstatus: draft\n---\n# OrderDesk\n## Problem\n**Primary.** Owners lose orders to slow WhatsApp "
              "replies (confirmed focus, HYP1).\nToday: owners check a shared phone manually.\n\n\nThe five interviews "
              "also surfaced stockouts in three accounts (EV1). The existing focus remains the founder's thesis "
              "(conflict: EV1 vs founder focus); relative frequency and impact are unknown.\n")
        p1, *_ = self.run_check(**{"product/vision.md": d6})
        self.assertEqual(p1, "P1: missing — a resolved conflict in the problem section of product/vision.md")
        later = DOCS["product/vision.md"] + "\n## Propuesta\n\nAhorra tiempo (conflict: EV1 vs HYP1).\n"
        self.assertEqual(self.run_check(**{"product/vision.md": later})[0], "P1: met")
        users = DOCS["product/users.md"].replace("Roles:", "Who: dueños (conflict: EV1 vs D1)\nRoles:")
        p1, *_ = self.run_check(**{"product/users.md": users})
        self.assertEqual(p1, "P1: missing — a resolved conflict on the primary segment (product/users.md)")

    def test_conflict_in_a_shared_annotation_keeps_p1_open(self):
        vision = DOCS["product/vision.md"].replace("(HYP1, EV1)", "(HYP1; conflict: EV1 vs founder focus)")
        self.assertIn("missing — a resolved conflict", self.run_check(**{"product/vision.md": vision})[0])
        users = DOCS["product/users.md"].replace("Roles:", "Who: dueños (D1; conflict: EV1 vs D1)\nRoles:")
        self.assertIn("missing — a resolved conflict", self.run_check(**{"product/users.md": users})[0])

    def test_empty_today_does_not_count(self):
        vision = DOCS["product/vision.md"].replace("Today: revisan el teléfono entre mesas.\n",
                                                   "Today:\n## Propuesta\n\nAhorra tiempo.\n")
        p1, *_ = self.run_check(**{"product/vision.md": vision})
        self.assertTrue(p1.startswith("P1: missing — today's alternative"), p1)

    def test_unresolved_today_keeps_p1_open(self):
        for today in ("TBD", "revisan el teléfono entre mesas (proposed)."):
            vision = DOCS["product/vision.md"].replace("revisan el teléfono entre mesas.", today)
            p1, *_ = self.run_check(**{"product/vision.md": vision})
            self.assertTrue(p1.startswith("P1: missing — a confirmed alternative"), p1)

    def test_proposed_primary_problem_keeps_p1_open(self):
        vision = DOCS["product/vision.md"].replace("(HYP1, EV1).", "(HYP1, EV1) (proposed).")
        p1, *_ = self.run_check(**{"product/vision.md": vision})
        self.assertEqual(p1, "P1: missing — a confirmed primary problem "
                             "(product/vision.md has it TBD, TODO or (proposed))")

    def test_proposed_primary_segment_keeps_p1_open(self):
        users = DOCS["product/users.md"].replace("(primary)", "(primary) (proposed)")
        p1, *_ = self.run_check(**{"product/users.md": users})
        self.assertEqual(p1, "P1: missing — a confirmed primary segment (product/users.md has it (proposed))")

    def test_adopted_source_found_whatever_the_key_order(self):
        config = '{"sources": [{"covers": "prd", "path": "docs/product/prd.md"}]}'
        p1, *_ = self.run_check(**{"config.json": config, "product/vision.md": None})
        self.assertIn("also judge docs/product/prd.md", p1)

    def test_status_rests_on_linked_evidence(self):
        hyps = DOCS["research/hypotheses.md"]
        *_, errs = self.run_check(**{"research/hypotheses.md": hyps.replace(
            "Uncertainty: high · Status: open\nBasis: founder statement\nValidate: EXP1",
            "Uncertainty: high · Status: supported\nBasis: founder statement\nValidate: EXP1")})
        self.assertEqual(errs, ["research/hypotheses.md: HYP2 is supported and no EV Supports names it"])
        evidence = DOCS["research/evidence.md"] + "Contradicts: HYP1 — ningún pedido perdido\n"
        *_, errs = self.run_check(**{"research/evidence.md": evidence, "research/hypotheses.md": hyps.replace(
            "Status: open\nBasis: founder statement\nValidate: preguntar",
            "Status: contradicted\nBasis: founder statement\nValidate: preguntar")})
        self.assertEqual(errs, [])


if __name__ == "__main__":
    unittest.main()
