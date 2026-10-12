import unittest

from scripts.run_official_experiments_2026 import summarize, time_budget, wilcoxon_exact


class WilcoxonExactTests(unittest.TestCase):
    def test_known_values(self):
        self.assertAlmostEqual(wilcoxon_exact(list(range(1, 11)))[1], 2 / 1024)
        self.assertAlmostEqual(wilcoxon_exact([1, -2, 3, -4, 5, -6, 7, -8, 9, -10])[1], 866 / 1024)
        self.assertEqual(wilcoxon_exact([0.0, 0.0]), (0.0, 1.0))


class TimeBudgetTests(unittest.TestCase):
    def test_mediana_do_sa2_no_lote(self):
        rows = [{"algoritmo": "sa2", "segundos": "600"}, {"algoritmo": "sa2", "segundos": "700"},
                {"algoritmo": "ils", "segundos": "900"}]
        seconds, source = time_budget(rows, 650.0)
        self.assertEqual(seconds, 650.0)
        self.assertIn("mediana de 2", source)

    def test_reserva_sem_sa2(self):
        self.assertEqual(time_budget([{"algoritmo": "ils", "segundos": "900"}], 123.0)[0], 123.0)
        self.assertIsNone(time_budget([], None)[0])


class SummarizeTests(unittest.TestCase):
    def _row(self, algorithm, seed, soft, **extra):
        row = {"algoritmo": algorithm, "semente": seed, "hard": 4, "deficit_carga_anual": 28.0,
               "excesso_capacidade": 0.0, "soft_total": soft, "avaliacoes": 100, "segundos": 10.0}
        row.update(extra)
        return row

    def test_colunas_de_h8_por_curso_sao_opcionais(self):
        floors = {"hard": 4, "deficit_carga_anual": 28}
        reference = {"hard_violations": 15, "guidance": {"deficit_carga_anual": 48.0}, "soft_total": 3.0}
        start = {"hard_violations": 5, "guidance": {"deficit_carga_anual": 33.0}, "soft_total": 2.26}
        old = [self._row("sa2", 1, 1.9), self._row("ils", 1, 2.0)]
        self.assertNotIn("H8 CC / SI", summarize(old, floors, reference, start))
        new = [self._row("sa2", 1, 1.9, h8_cc=2, h8_si=2), self._row("ils", 1, 2.0, h8_cc=3, h8_si=1)]
        text = summarize(new, floors, reference, start)
        self.assertIn("H8 CC / SI", text)
        self.assertIn("| 3 / 1 |", text)
        self.assertIn("`ils`: `sa2` melhor em 1", text)


if __name__ == "__main__":
    unittest.main()
