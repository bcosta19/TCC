import json
import tempfile
import unittest
from pathlib import Path

from scripts.plot_convergence_2026 import curves, sample, write_outputs


class ConvergenceTests(unittest.TestCase):
    def test_amostragem_em_escada(self):
        progress = [{"evaluations": 10, "soft_total": 3.0}, {"evaluations": 30, "soft_total": 2.0}]
        self.assertEqual(sample(progress, "soft_total", [5, 10, 20, 30, 40]), [None, 3.0, 3.0, 2.0, 2.0])

    def test_mediana_entre_sementes_e_saidas(self):
        runs = [
            {"algorithm": "sa2", "evaluations": 40, "progress": [{"evaluations": 10, "soft_total": 3.0}, {"evaluations": 40, "soft_total": 1.0}]},
            {"algorithm": "sa2", "evaluations": 40, "progress": [{"evaluations": 10, "soft_total": 5.0}, {"evaluations": 40, "soft_total": 3.0}]},
            {"algorithm": "sa2", "evaluations": 40, "progress": [{"evaluations": 10, "soft_total": 4.0}, {"evaluations": 40, "soft_total": 2.0}]},
            {"algorithm": "ils", "evaluations": 20, "progress": [{"evaluations": 10, "soft_total": 2.5}]},
            {"algorithm": "sem_progresso", "evaluations": 20},
        ]
        grid, medians, finals = curves(runs, "soft_total", 10, None)
        self.assertEqual(grid, [10, 20, 30, 40])
        self.assertEqual(medians["sa2"], [4.0, 4.0, 4.0, 2.0])
        self.assertEqual(medians["ils"], [2.5, 2.5, 2.5, 2.5])
        self.assertEqual(finals, {"ils": 20, "sa2": 40})
        self.assertNotIn("sem_progresso", medians)
        with tempfile.TemporaryDirectory() as folder:
            write_outputs(Path(folder), "soft_total", grid, medians, finals, "teste")
            tex = (Path(folder) / "convergencia_soft_total.tex").read_text(encoding="utf-8")
            csv_text = (Path(folder) / "convergencia_soft_total.csv").read_text(encoding="utf-8")
        self.assertIn("\\addplot+[mark=none, thick] coordinates {(10,2.500000)", tex)
        self.assertIn("ILS", tex)
        self.assertTrue(csv_text.startswith("avaliacoes,ils,sa2"))

    def test_sem_progresso_falha_com_mensagem(self):
        with self.assertRaises(SystemExit):
            curves([{"algorithm": "x", "evaluations": 1}], "soft_total", 10, None)


if __name__ == "__main__":
    unittest.main()
