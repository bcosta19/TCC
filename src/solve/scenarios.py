"""Cenários de acoplamento entre as grades de CC e SI (Seção 9 do modelo).

- **E3 (conjunto):** uma busca única com as duas grades ativas em H8.
- **E1 (CC → SI):** etapa 1 otimiza as turmas que atendem CC (exclusivas e
  compartilhadas) com só os grupos de CC ativos em H8; as turmas exclusivas de
  SI ficam congeladas na partida, como plano de fundo. Etapa 2 congela tudo
  que atende CC e otimiza só as exclusivas de SI, com todos os grupos ativos.
- **E2 (SI → CC):** simétrico.

As duas etapas usam o mesmo algoritmo, a mesma função objetivo (restrita às
decisões livres pelos indicadores de fixo) e dividem o orçamento pela fração
``fracao_etapa1``. A solução final é expressa sobre o payload completo e
avaliada com as duas grades ativas, para ser comparável ao E3. O "custo de ir
depois" é a diferença entre E1 e E2 (mesma semente) nessa avaliação final.
"""

from __future__ import annotations

import copy

from src.solve.direct_objective import evaluate
from src.solve.integrated import SearchResult, copy_solution_payload, objective_key
from src.solve.validation import validate_solution

COURSES = ("CC", "SI")
SCENARIOS = {"E3": None, "E1": ("CC", "SI"), "E2": ("SI", "CC")}
MUTABLE = ("professor", "professores_alocados", "encontros")
FROZEN = {"professor_fixo": True, "horario_fixo": True, "sala_fixa": True}


def class_courses(item: dict) -> set[str]:
    """Cursos atendidos pela turma: ``curriculos`` ou ``curso`` (``"CC;SI"`` para compartilhadas)."""
    values = item.get("curriculos")
    if not isinstance(values, (list, tuple, set)) or not values:
        values = str(item.get("curso", "") or "").split(";")
    return {str(v).strip().upper() for v in values if str(v).strip()}


def stage_specs(payload: dict, first: str, second: str) -> list[dict]:
    """As duas etapas de um cenário sequencial, com cursos ativos em H8 e turmas livres."""
    classes = payload.get("classes", [])
    serves_first = {item["id"] for item in classes if first in class_courses(item)}
    only_second = {item["id"] for item in classes if class_courses(item) == {second}}
    return [
        {"etapa": 1, "cursos_ativos": [first], "turmas_livres": serves_first},
        {"etapa": 2, "cursos_ativos": [first, second], "turmas_livres": only_second},
    ]


def restrict_payload(payload: dict, active_courses: list[str], free_ids: set[str]) -> dict:
    """Payload de uma etapa: só ``active_courses`` contam em H8 e só ``free_ids`` podem se mover.

    O congelamento usa os mesmos indicadores que a instância já usa para turmas
    fixas, então vizinhanças, guloso e validação estrutural funcionam sem mudança.
    """
    stage = copy_solution_payload(payload)
    stage["h8_cursos_ativos"] = list(active_courses)
    stage["classes"] = [item if item["id"] in free_ids else {**item, **FROZEN} for item in stage["classes"]]
    return stage


def transplant(target: dict, solution: dict) -> dict:
    """Copia as decisões (professor, atribuição e encontros) de ``solution`` para uma cópia de ``target``."""
    decisions = {item["id"]: item for item in solution.get("classes", [])}
    result = copy_solution_payload(target)
    for item in result["classes"]:
        source = decisions[item["id"]]
        for key in MUTABLE:
            if key in source:
                item[key] = copy.deepcopy(source[key])
            else:
                item.pop(key, None)
    return result


def scaled_settings(settings: dict, fraction: float) -> dict:
    """Orçamento da etapa: ``avaliacoes`` e ``segundos`` multiplicados por ``fraction``."""
    scaled = dict(settings)
    if "avaliacoes" in scaled:
        scaled["avaliacoes"] = max(1, int(round(int(scaled["avaliacoes"]) * fraction)))
    if "segundos" in scaled:
        scaled["segundos"] = float(scaled["segundos"]) * fraction
    return scaled


def curriculum_conflicts_by_course(payload: dict) -> dict[str, int]:
    """Violações de H8 por grade, avaliando a solução com um curso ativo de cada vez."""
    return {
        course: int(evaluate({**payload, "h8_cursos_ativos": [course]})["hard"]["conflitos_curriculares"])
        for course in COURSES
    }


def run_scenario(solver, start: dict, seed: int, settings: dict, scenario: str, stage1_fraction: float = 0.5) -> SearchResult:
    """Executa ``solver(payload, seed, settings)`` no cenário pedido, partindo de ``start``.

    No E3 é uma chamada direta. Nos sequenciais, cada etapa recebe o payload
    restrito e a solução volta ao payload completo antes da etapa seguinte. O
    resultado final é validado contra a partida e avaliado com as duas grades.
    """
    if scenario not in SCENARIOS:
        raise ValueError(f"Cenário desconhecido: {scenario} (use {', '.join(SCENARIOS)})")
    order = SCENARIOS[scenario]
    if order is None:
        result = solver(start, seed, settings)
        result.metadata.update({"cenario": scenario, "h8_por_curso": curriculum_conflicts_by_course(result.solution)})
        return result
    if not 0 < stage1_fraction < 1:
        raise ValueError("fracao_etapa1 deve estar entre 0 e 1")
    current = start
    stages, progress, evaluations = [], [], 0
    for spec, fraction in zip(stage_specs(start, *order), (stage1_fraction, 1 - stage1_fraction)):
        stage_payload = restrict_payload(current, spec["cursos_ativos"], spec["turmas_livres"])
        result = solver(stage_payload, seed, scaled_settings(settings, fraction))
        validate_solution(stage_payload, result.solution)
        current = transplant(current, result.solution)
        for entry in result.metadata.get("progress", []):
            progress.append({**entry, "evaluations": evaluations + entry["evaluations"], "etapa": spec["etapa"]})
        evaluations += int(result.metadata.get("evaluations", 0))
        stages.append({
            "etapa": spec["etapa"],
            "cursos_ativos": spec["cursos_ativos"],
            "turmas_livres": len(spec["turmas_livres"]),
            "objetivo_etapa": list(objective_key(result.evaluation)),
            "objetivo_completo": list(objective_key(evaluate(current))),
            "metadata": {k: v for k, v in result.metadata.items() if k != "progress"},
        })
    validate_solution(start, current)
    final = evaluate(current)
    return SearchResult(current, final, {
        "algorithm": stages[-1]["metadata"].get("algorithm"),
        "seed": seed,
        "cenario": scenario,
        "ordem": list(order),
        "fracao_etapa1": stage1_fraction,
        "evaluations": evaluations,
        "etapas": stages,
        "h8_por_curso": curriculum_conflicts_by_course(current),
        "progress": progress,
    })
