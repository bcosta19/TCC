import copy
import unittest

from src.solve.direct_objective import evaluate
from src.solve.integrated import SearchResult, greedy_improve, solve_sa2
from src.solve.scenarios import (
    class_courses,
    curriculum_conflicts_by_course,
    restrict_payload,
    run_scenario,
    scaled_settings,
    stage_specs,
    transplant,
)
from src.solve.validation import validate_solution


def _class(ident, course, groups, teacher, day, room, flexible=False):
    item = {
        "id": ident,
        "semestre": "2026-1",
        "codigo": f"TCC{ident}",
        "curso": course,
        "curriculos": course.split(";"),
        "origem": "IC",
        "obrigatoria": True,
        "grupos_curriculares": groups,
        "professor": teacher,
        "professores_alocados": [teacher],
        "professores_habilitados": [teacher],
        "professor_fixo": True,
        "sala_fixa": True,
        "horario_fixo": not flexible,
        "capacidade_turma": 30,
        "encontros": [{"dia": day, "inicio": "18:00", "fim": "20:00", "sala": room, "requer_laboratorio": False}],
    }
    if flexible:
        item["dominio_horarios"] = [
            [{"dia": "segunda", "inicio": "18:00", "fim": "20:00"}],
            [{"dia": "terca", "inicio": "18:00", "fim": "20:00"}],
        ]
    return item


def coupled_payload():
    """A turma compartilhada ``sh`` choca com CC na segunda e com SI na terça."""
    return {
        "min_obrigatorias_ano": 1,
        "prioridades_professores": {"Ana": 1.0, "Bruno": 1.0, "Carla": 1.0},
        "teachers": [{"name": n, "incluido_h12": True} for n in ("Ana", "Bruno", "Carla")],
        "rooms": [{"id": r, "capacidade_estimada": 40, "laboratorio": False} for r in ("301", "302", "303")],
        "classes": [
            _class("cc1", "CC", ["CC-P1"], "Ana", "segunda", "301"),
            _class("sh", "CC;SI", ["CC-P1", "SI-P1"], "Bruno", "segunda", "302", flexible=True),
            _class("si1", "SI", ["SI-P1"], "Carla", "terca", "303"),
        ],
    }


def greedy_solver(payload, seed, settings):
    solution, meta = greedy_improve(payload)
    return SearchResult(solution, evaluate(solution), {
        "algorithm": "guloso", "evaluations": meta["evaluations"],
        "progress": [{"evaluations": 1, "soft_total": 0.0}],
    })


class ActiveCoursesTests(unittest.TestCase):
    def test_h8_conta_so_os_cursos_ativos(self):
        payload = coupled_payload()
        self.assertEqual(evaluate(payload)["hard"]["conflitos_curriculares"], 1)
        self.assertEqual(evaluate({**payload, "h8_cursos_ativos": ["CC"]})["hard"]["conflitos_curriculares"], 1)
        self.assertEqual(evaluate({**payload, "h8_cursos_ativos": ["SI"]})["hard"]["conflitos_curriculares"], 0)
        self.assertEqual(curriculum_conflicts_by_course(payload), {"CC": 1, "SI": 0})

    def test_cursos_da_turma(self):
        payload = coupled_payload()
        self.assertEqual([class_courses(item) for item in payload["classes"]], [{"CC"}, {"CC", "SI"}, {"SI"}])
        self.assertEqual(class_courses({"curso": "SI"}), {"SI"})


class StageTests(unittest.TestCase):
    def test_etapas_de_e1(self):
        first, second = stage_specs(coupled_payload(), "CC", "SI")
        self.assertEqual((first["cursos_ativos"], first["turmas_livres"]), (["CC"], {"cc1", "sh"}))
        self.assertEqual((second["cursos_ativos"], second["turmas_livres"]), (["CC", "SI"], {"si1"}))

    def test_restricao_congela_sem_tocar_o_original(self):
        payload = coupled_payload()
        original = copy.deepcopy(payload)
        stage = restrict_payload(payload, ["CC"], {"cc1", "sh"})
        self.assertEqual(payload, original)
        by_id = {item["id"]: item for item in stage["classes"]}
        self.assertFalse(by_id["sh"]["horario_fixo"])
        self.assertTrue(by_id["si1"]["horario_fixo"] and by_id["si1"]["professor_fixo"] and by_id["si1"]["sala_fixa"])
        self.assertEqual(stage["h8_cursos_ativos"], ["CC"])
        validate_solution(stage, stage)

    def test_transplante_leva_so_as_decisoes(self):
        payload = coupled_payload()
        stage = restrict_payload(payload, ["CC"], {"cc1"})
        stage["classes"][1]["encontros"][0]["dia"] = "terca"
        merged = transplant(payload, stage)
        self.assertNotIn("h8_cursos_ativos", merged)
        self.assertEqual(merged["classes"][1]["encontros"][0]["dia"], "terca")
        # O congelamento da etapa não vaza para o payload completo.
        self.assertFalse(merged["classes"][1]["horario_fixo"])
        validate_solution(payload, merged)

    def test_orcamento_escalado(self):
        self.assertEqual(scaled_settings({"avaliacoes": 100, "x": 1}, 0.5), {"avaliacoes": 50, "x": 1})
        self.assertEqual(scaled_settings({"segundos": 10.0}, 0.25), {"segundos": 2.5})


class RunScenarioTests(unittest.TestCase):
    def test_e1_resolve_cc_e_empurra_o_choque_para_si(self):
        payload = coupled_payload()
        result = run_scenario(greedy_solver, payload, 1, {}, "E1")
        self.assertEqual(result.metadata["h8_por_curso"], {"CC": 0, "SI": 1})
        self.assertEqual(result.solution["classes"][1]["encontros"][0]["dia"], "terca")
        self.assertEqual([stage["etapa"] for stage in result.metadata["etapas"]], [1, 2])
        self.assertEqual(result.metadata["etapas"][0]["objetivo_etapa"][0], 0.0)
        self.assertEqual(result.metadata["etapas"][0]["objetivo_completo"][0], 1.0)
        self.assertEqual(result.metadata["progress"][1]["evaluations"], 1 + result.metadata["etapas"][0]["metadata"]["evaluations"])
        self.assertEqual(payload, coupled_payload())

    def test_e2_mantem_si_sem_choque(self):
        result = run_scenario(greedy_solver, coupled_payload(), 1, {}, "E2")
        self.assertEqual(result.metadata["h8_por_curso"], {"CC": 1, "SI": 0})
        self.assertEqual(result.metadata["ordem"], ["SI", "CC"])

    def test_e3_e_chamada_direta(self):
        result = run_scenario(greedy_solver, coupled_payload(), 1, {}, "E3")
        self.assertEqual(result.metadata["cenario"], "E3")
        self.assertEqual(result.metadata["h8_por_curso"], {"CC": 1, "SI": 0})

    def test_sa2_nos_cenarios_sequenciais_valida_contra_a_partida(self):
        payload = coupled_payload()
        config = {"avaliacoes": 120, "fracao_fase1": 0.2, "aceitacao_inicial": 0.5, "aceitacao_final": 0.01, "amostra_calibracao": 10}
        for scenario in ("E1", "E2"):
            with self.subTest(cenario=scenario):
                result = run_scenario(solve_sa2, payload, 7, config, scenario)
                validate_solution(payload, result.solution)
                self.assertEqual(result.evaluation, evaluate(result.solution))
                self.assertLessEqual(result.metadata["evaluations"], 120 + 2)
                self.assertEqual(result.metadata["algorithm"], "sa2")

    def test_rejeita_cenario_e_fracao_invalidos(self):
        with self.assertRaises(ValueError):
            run_scenario(greedy_solver, coupled_payload(), 1, {}, "E9")
        with self.assertRaises(ValueError):
            run_scenario(greedy_solver, coupled_payload(), 1, {}, "E1", stage1_fraction=1.0)


if __name__ == "__main__":
    unittest.main()
