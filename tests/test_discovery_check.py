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
                              "For: EV1\nValidate: preguntar a cinco dueños por su último viernes\n\n"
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
                path = repo / ".kickoff" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            return check.check(repo, deep)

    def test_valid_documents(self):
        p1, strength, errs = self.run_check()
        self.assertEqual((p1, strength, errs), ("P1: met", "none", []))

    def test_errors_seen_in_evals(self):
        hyps = DOCS["research/hypotheses.md"]
        _, _, errs = self.run_check(deep=True, **{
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

    def test_deep_needs_an_exp_per_critical_hypothesis(self):
        _, _, errs = self.run_check(deep=True, **{"research/validation.md": DOCS["research/validation.md"].split("## EXP1")[0]})
        self.assertIn("research/hypotheses.md: HYP2 is critical and no EXP tests it (deep)", errs)

    def test_p1_missing_and_open_questions(self):
        p1, _, _ = self.run_check(**{"product/users.md": "---\nstatus: draft\n---\n# Usuarios\n\n## SEG1. Restaurantes\n"})
        self.assertTrue(p1.startswith("P1: missing — a primary segment"))
        vision = DOCS["product/vision.md"] + "\n## Preguntas abiertas\n\n| Pregunta | Dueño | Fecha |\n| --- | --- | --- |\n| ¿Quién paga? | Fundador | — |\n"
        p1, _, _ = self.run_check(**{"product/vision.md": vision})
        self.assertTrue(p1.startswith("P1: met, unless"))

    def test_strength_follows_evidence_types(self):
        _, strength, errs = self.run_check(**{"research/evidence.md": DOCS["research/evidence.md"].replace("Type: founder", "Type: interview")})
        self.assertEqual(strength, "limited")
        self.assertIn("research/validation.md: Evidence strength 'none', the evidence entries support 'limited'", errs)


if __name__ == "__main__":
    unittest.main()
