"""Curvas de convergência do experimento oficial de 2026.

Lê ``execucoes.json`` de um rótulo em ``dados/processados/experimento_oficial_2026/``
e, para cada algoritmo, calcula a mediana entre sementes do melhor valor
encontrado até cada ponto de uma grade de avaliações (o ``progress`` gravado
pelos algoritmos é uma função escada do melhor-até-agora; entre checkpoints,
vale o último valor conhecido, e depois do fim da execução vale o valor final).

Saídas, na pasta do rótulo: ``convergencia_<metrica>.csv`` (grade × algoritmo)
e ``convergencia_<metrica>.tex`` (um ``\\addplot coordinates`` por algoritmo,
para colar num ``axis`` do pgfplots).

Exemplo:

    python scripts/plot_convergence_2026.py --rotulo e3_completo
    python scripts/plot_convergence_2026.py --rotulo e3_completo --metrica deficit_carga_anual --passo 2500
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dados" / "processados" / "experimento_oficial_2026"
METRICS = ("soft_total", "deficit_carga_anual", "hard_violations", "excesso_capacidade", "score")
LABELS = {
    "sa2": "SA lexicográfico (sa2)", "ils": "ILS", "vns": "VNS", "sa": "SA de v1–v3",
    "sa_pyoptframe": "BasicSA (pyoptframe)", "ils_pyoptframe": "ILSLevels (pyoptframe)",
}


def metric_value(entry: dict, metric: str) -> float | None:
    if metric in entry:
        return float(entry[metric])
    # Execuções anteriores a 12/10/2026 gravavam só score, hard e déficit;
    # o score é hard × 10⁶ + soft, então o soft é recuperável.
    if metric == "soft_total" and "score" in entry and "hard_violations" in entry:
        return float(entry["score"]) - float(entry["hard_violations"]) * 1_000_000
    return None


def sample(progress: list[dict], metric: str, grid: list[int]) -> list[float | None]:
    """Valor do melhor-até-agora em cada ponto da grade (``None`` antes do primeiro checkpoint)."""
    points = sorted((int(p["evaluations"]), v) for p in progress if (v := metric_value(p, metric)) is not None)
    values, index, current = [], 0, None
    for x in grid:
        while index < len(points) and points[index][0] <= x:
            current = points[index][1]
            index += 1
        values.append(current)
    return values


def curves(runs: list[dict], metric: str, step: int, maximum: int | None) -> tuple[list[int], dict[str, list[float | None]], dict[str, int]]:
    by_algorithm: dict[str, list[dict]] = {}
    for run in runs:
        if run.get("progress"):
            by_algorithm.setdefault(run["algorithm"], []).append(run)
    if not by_algorithm:
        raise SystemExit("Nenhuma execução com `progress` neste rótulo.")
    maximum = maximum or max(int(run["evaluations"]) for items in by_algorithm.values() for run in items)
    grid = list(range(step, maximum + 1, step))
    medians, final_evaluations = {}, {}
    for name, items in sorted(by_algorithm.items()):
        sampled = [sample(run["progress"], metric, grid) for run in items]
        medians[name] = [
            statistics.median(v for v in column if v is not None) if any(v is not None for v in column) else None
            for column in zip(*sampled)
        ]
        final_evaluations[name] = int(statistics.median(int(run["evaluations"]) for run in items))
    return grid, medians, final_evaluations


def write_outputs(folder: Path, metric: str, grid: list[int], medians: dict, finals: dict, label: str) -> None:
    names = list(medians)
    with (folder / f"convergencia_{metric}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["avaliacoes", *names])
        for i, x in enumerate(grid):
            writer.writerow([x, *["" if medians[n][i] is None else f"{medians[n][i]:.6f}" for n in names]])
    lines = [f"% Curvas de convergência ({metric}, mediana entre sementes) — rótulo {label}.",
             "% Gerado por scripts/plot_convergence_2026.py; colar dentro de um ambiente axis do pgfplots.",
             "% Avaliações finais (mediana por algoritmo): " + ", ".join(f"{n}={finals[n]}" for n in names)]
    for name in names:
        coords = " ".join(f"({x},{v:.6f})" for x, v in zip(grid, medians[name]) if v is not None)
        lines += [f"\\addplot+[mark=none, thick] coordinates {{{coords}}};",
                  f"\\addlegendentry{{{LABELS.get(name, name)}}}"]
    (folder / f"convergencia_{metric}.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rotulo", required=True)
    parser.add_argument("--metrica", choices=METRICS, default="soft_total")
    parser.add_argument("--passo", type=int, default=5000)
    parser.add_argument("--maximo", type=int, help="Última avaliação da grade (padrão: a maior execução)")
    args = parser.parse_args()

    folder = OUTPUT / args.rotulo
    runs = json.loads((folder / "execucoes.json").read_text(encoding="utf-8"))["execucoes"]
    grid, medians, finals = curves(runs, args.metrica, args.passo, args.maximo)
    write_outputs(folder, args.metrica, grid, medians, finals, args.rotulo)
    last = {n: next((v for v in reversed(vals) if v is not None), math.nan) for n, vals in medians.items()}
    print(f"{args.metrica} ao fim da grade ({grid[-1]} avaliações): " + ", ".join(f"{n}={v:.3f}" for n, v in last.items()))
    print(f"Saída: {folder.relative_to(ROOT)}/convergencia_{args.metrica}.{{csv,tex}}")


if __name__ == "__main__":
    sys.exit(main())
