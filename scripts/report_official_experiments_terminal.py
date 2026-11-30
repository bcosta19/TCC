"""Relatório visual em terminal dos experimentos oficiais de 2026.

Exibe tabelas comparativas formatadas (Rich), gráficos de barra e
evolução da convergência diretamente no terminal.

Uso:
    python scripts/report_official_experiments_terminal.py
    python scripts/report_official_experiments_terminal.py --cenario E3
"""

from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import pandas as pd
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = ROOT / "dados" / "processados" / "experimento_oficial_2026"
console = Console()

ALG_NAMES = {
    "sa2": "SA 2-Fases (Próprio)",
    "sa_pyoptframe": "BasicSA (pyoptframe)",
    "vns": "VNS (Próprio)",
    "ils_pyoptframe": "ILSLevels (pyoptframe)",
    "ils": "ILS (Próprio)",
}


def load_all_data() -> dict[str, pd.DataFrame]:
    data = {}
    for cenario_dir, code in [("e1_completo", "E1"), ("e2_completo", "E2"), ("e3_completo", "E3")]:
        path = EXP_DIR / cenario_dir / "resultados.csv"
        if path.exists():
            df = pd.read_csv(path)
            data[code] = df
    return data


def load_convergence(cenario_label: str) -> pd.DataFrame | None:
    path = EXP_DIR / f"{cenario_label.lower()}_completo" / "convergencia_soft_total.csv"
    if path.exists():
        return pd.read_csv(path)
    return None


def print_header():
    txt = (
        "[bold cyan]TCC UFF — Ciência da Computação[/bold cyan]\n"
        "[bold white]Metaheurísticas para Timetabling & Classrooms no IC-UFF[/bold white]\n"
        "[dim]Análise da Rodada Oficial de Experimentos (10 Sementes de Avaliação × 5 Algoritmos × 3 Cenários)[/dim]"
    )
    console.print(Panel(txt, title="[bold green]RESULTADOS EXPERIMENTAIS 2026[/bold green]", border_style="cyan", box=box.DOUBLE))


def print_scenarios_comparison(data: dict[str, pd.DataFrame]):
    console.rule("[bold yellow]1. SÍNTESE COMPARATIVA ENTRE CENÁRIOS (MEDIANAS)[/bold yellow]")

    table = Table(box=box.ROUNDED, header_style="bold cyan", show_lines=True)
    table.add_column("Cenário", style="bold white")
    table.add_column("Descrição / Política", style="dim")
    table.add_column("Hard", justify="center")
    table.add_column("H8 (CC/SI)", justify="center")
    table.add_column("Déficit", justify="center")
    table.add_column("Melhor Soft", justify="center", style="green")
    table.add_column("Destaque", style="yellow")

    cen_desc = {
        "E1": "CC primeiro → exclusivas de CC congeladas",
        "E2": "SI primeiro → exclusivas de SI congeladas",
        "E3": "Conjunto (Otimização Simultânea)",
    }

    # Baselines
    table.add_row(
        "Piso Est.", "Limite estrutural da instância",
        "[bold green]4.0[/bold green]", "0 / 4", "[bold green]28.0[/bold green]", "-", "Teórico / Instância"
    )
    table.add_row(
        "Horário Real", "Quadro praticado em 2026",
        "[bold red]15.0[/bold red]", "0 / 12 (sala=3)", "[bold red]48.0[/bold red]", "3.000", "Baseline Histórico"
    )
    table.add_row(
        "Partida (Guloso)", "Construtivo determinístico",
        "[yellow]5.0[/yellow]", "1 / 4", "[yellow]33.0[/yellow]", "2.264", "Ponto de Partida"
    )

    for code in ["E1", "E2", "E3"]:
        if code not in data:
            continue
        df = data[code]
        sa2_row = df[df["algoritmo"] == "sa2"]
        best_soft_alg = df.groupby("algoritmo")["soft_total"].median().idxmin()
        best_soft_val = df.groupby("algoritmo")["soft_total"].median().min()

        hard_med = sa2_row["hard"].median()
        h8_cc = sa2_row["h8_cc"].median()
        h8_si = sa2_row["h8_si"].median()
        def_med = sa2_row["deficit_carga_anual"].median()

        table.add_row(
            f"[bold cyan]{code}[/bold cyan]",
            cen_desc.get(code, ""),
            f"{hard_med:.1f}",
            f"{int(h8_cc)} / {int(h8_si)}",
            f"{def_med:.1f}",
            f"{best_soft_val:.3f}",
            f"{ALG_NAMES.get(best_soft_alg, best_soft_alg)}"
        )

    console.print(table)
    console.print(
        "[dim]Nota: Piso hard = 4 (espelho inevitável TCC00332 × TCC00354 em SI). "
        "Piso déficit = 28 (cobertura ótima de carga docente anual). Excesso de capacidade = 0 em todos os cenários (exceto ILS em E2).[/dim]\n"
    )


def print_scenario_detail(df: pd.DataFrame, cenario_label: str):
    console.rule(f"[bold yellow]2. DESEMPENHO DOS ALGORITMOS NO CENÁRIO {cenario_label}[/bold yellow]")

    table = Table(box=box.ROUNDED, header_style="bold magenta", show_lines=True)
    table.add_column("Algoritmo", style="bold white")
    table.add_column("Hard [Min-Max]", justify="center")
    table.add_column("H8 CC / SI", justify="center")
    table.add_column("Déficit H12", justify="center")
    table.add_column("Soft Total (Med ± DP)", justify="center")
    table.add_column("Aval. / Tempo", justify="center")

    for alg in ["sa2", "sa_pyoptframe", "vns", "ils_pyoptframe", "ils"]:
        sub = df[df["algoritmo"] == alg]
        if sub.empty:
            continue
        h_med = sub["hard"].median()
        h_min, h_max = sub["hard"].min(), sub["hard"].max()
        h8_cc = int(sub["h8_cc"].median())
        h8_si = int(sub["h8_si"].median())
        d_med = sub["deficit_carga_anual"].median()
        d_min, d_max = sub["deficit_carga_anual"].min(), sub["deficit_carga_anual"].max()
        s_med = sub["soft_total"].median()
        s_std = sub["soft_total"].std()
        aval_med = int(sub["avaliacoes"].median())
        time_med = sub["segundos"].median()

        h_str = f"[bold green]{h_med:.0f}[/bold green]" if h_med <= 4 else f"[yellow]{h_med:.1f}[/yellow]"
        h_col = f"{h_str} [{h_min}-{h_max}]"
        d_str = f"[bold green]{d_med:.0f}[/bold green]" if d_med <= 28 else f"[yellow]{d_med:.1f}[/yellow]"
        d_col = f"{d_str} [{d_min:.0f}-{d_max:.0f}]"
        s_col = f"[bold cyan]{s_med:.3f}[/bold cyan] ± [dim]{s_std:.3f}[/dim]"
        perf_col = f"{aval_med//1000}k / {time_med:.0f}s"

        table.add_row(
            ALG_NAMES.get(alg, alg),
            h_col,
            f"{h8_cc} / {h8_si}",
            d_col,
            s_col,
            perf_col
        )

    console.print(table)
    console.print()


def print_soft_breakdown(df: pd.DataFrame, cenario_label: str):
    console.rule(f"[bold yellow]3. DECOMPOSIÇÃO DOS CRITÉRIOS SUAVES (SOFT) — CENÁRIO {cenario_label}[/bold yellow]")

    table = Table(box=box.SIMPLE_HEAVY, header_style="bold cyan")
    table.add_column("Algoritmo", style="bold white", width=24)
    table.add_column("Janelas Alunos ↓\n(Real: 46 | Guloso: 33)", justify="center")
    table.add_column("Dias Trab. Docente ↓\n(Real: 233 | Guloso: 251)", justify="center")
    table.add_column("Desperdício Sala ↓\n(Real: 2229 | Guloso: 1646)", justify="center")
    table.add_column("Rodízio Semestre ↓\n(Real: 38 | Guloso: 31)", justify="center")
    table.add_column("Pref. Docente ↑ (Neg)\n(Real: -79.3 | Guloso: -86.1)", justify="center")

    for alg in ["sa2", "sa_pyoptframe", "vns", "ils_pyoptframe", "ils"]:
        sub = df[df["algoritmo"] == alg]
        if sub.empty:
            continue
        jan = sub["janelas"].median()
        dias = sub["dias_trabalhados"].median()
        desp = sub["desperdicio_capacidade"].median()
        rod = sub["rodizio_semestre"].median()
        pref = sub["preferencia_priorizada"].median()

        table.add_row(
            ALG_NAMES.get(alg, alg),
            f"[bold green]{jan:.1f}[/bold green]" if jan < 22 else f"{jan:.1f}",
            f"{dias:.1f}",
            f"{desp:.0f}",
            f"[green]{rod:.1f}[/green]" if rod < 28 else f"{rod:.1f}",
            f"[cyan]{pref:.1f}[/cyan]"
        )

    console.print(table)
    console.print(
        "[dim]Interpretação: Os algoritmos reduzem janelas de alunos em até 60% e maximizam preferências docentes, "
        "com pequeno aumento em dias trabalhados (troca justificada pelo peso normalizado).[/dim]\n"
    )


def print_ascii_bars(df: pd.DataFrame, cenario_label: str):
    console.rule(f"[bold yellow]4. REPRESENTAÇÃO GRÁFICA — QUALIDADE DO SOFT TOTAL (CENÁRIO {cenario_label})[/bold yellow]")

    # Show horizontal bar representation
    # Lower is better. Baseline real = 3.000, Guloso = 2.264
    console.print("[dim]Escala de Soft Total (Menor é melhor | Baseline Real = 3.000 | Guloso = 2.264):[/dim]\n")

    items = [
        ("Horário Real (Baseline)", 3.000, "red"),
        ("Partida Gulosa", 2.264, "yellow"),
    ]
    for alg in ["ils", "sa2", "ils_pyoptframe", "vns", "sa_pyoptframe"]:
        sub = df[df["algoritmo"] == alg]
        if not sub.empty:
            med = sub["soft_total"].median()
            color = "green" if med < 2.0 else "cyan"
            items.append((ALG_NAMES.get(alg, alg), med, color))

    # sort by score descending for visual progression
    items.sort(key=lambda x: x[1], reverse=True)

    max_val = 3.2
    bar_width = 45

    for name, val, col in items:
        filled = int((val / max_val) * bar_width)
        bar = "█" * filled + "░" * (bar_width - filled)
        console.print(f"{name:>25} │ [{col}]{bar}[/{col}] │ [bold {col}]{val:.3f}[/bold {col}]")
    console.print()


def print_convergence_ascii(cenario_label: str):
    df_c = load_convergence(cenario_label)
    if df_c is None:
        return

    console.rule(f"[bold yellow]5. CONVERGÊNCIA TEMPORAL DO SOFT TOTAL ({cenario_label})[/bold yellow]")
    console.print("[dim]Mediana do melhor soft_total ao longo das avaliações (5k a 100k):[/dim]\n")

    eval_checkpoints = [5000, 20000, 40000, 60000, 80000, 100000]
    table = Table(box=box.SIMPLE, header_style="bold cyan")
    table.add_column("Avaliações", justify="right", style="dim")
    for alg in ["sa2", "sa_pyoptframe", "vns", "ils_pyoptframe", "ils"]:
        if alg in df_c.columns:
            table.add_column(ALG_NAMES.get(alg, alg), justify="center")

    for ev in eval_checkpoints:
        sub = df_c[df_c["avaliacoes"] == ev]
        if sub.empty:
            continue
        row_vals = [f"{ev//1000}k"]
        for alg in ["sa2", "sa_pyoptframe", "vns", "ils_pyoptframe", "ils"]:
            if alg in df_c.columns:
                val = sub[alg].values[0]
                row_vals.append(f"{val:.3f}" if pd.notna(val) else "-")
        table.add_row(*row_vals)

    console.print(table)
    console.print(
        "[dim]Comportamento observado: O SA lexicográfico (sa2) dedica a Fase 1 (primeiros 20k) para liquidar o déficit de H12, "
        "iniciando o recozimento do soft a partir daí. O sa_pyoptframe e VNS melhoram o soft rapidamente desde o início.[/dim]\n"
    )


def print_paired_comparison():
    console.rule("[bold yellow]6. TESTES ESTATÍSTICOS PAREADOS (WILCOXON EXATO CONTRA sa2)[/bold yellow]")

    tests = [
        ("E3", "ils", "sa2 vence 10/10", "0.062 / 0.002* / 0.014*", "sa2 domina em déficit e soft"),
        ("E3", "ils_pyoptframe", "sa2 vence 10/10", "0.125 / 0.002* / 0.037*", "sa2 garante menor déficit de carga"),
        ("E3", "vns", "sa2 vence 10/10", "0.250 / 0.004* / 0.004*", "sa2 atinge piso de déficit; VNS empata em hard"),
        ("E3", "sa_pyoptframe", "sa2 vence 4/10", "1.000 / 0.500 / 0.010*", "sa_pyoptframe superior no soft; sa2 100% no piso"),
        ("E1", "ils", "sa2 vence 10/10", "0.031* / 0.016* / 0.049*", "sa2 domina em todos os níveis"),
        ("E1", "sa_pyoptframe", "sa2 vence 1/10", "1.000 / 1.000 / 0.002*", "sa_pyoptframe vence significativamente no soft"),
        ("E2", "todos os métodos", "sa2 vence maioria", ">= 0.34 / <= 0.016* / var.", "Todos travados em hard=5 pelo sequenciamento SI→CC"),
    ]

    table = Table(box=box.ROUNDED, header_style="bold yellow", show_lines=True)
    table.add_column("Cen", justify="center")
    table.add_column("Algoritmo vs sa2", style="bold")
    table.add_column("Placar Lex.", justify="center")
    table.add_column("Wilcoxon p-valor\n(Hard / Déficit / Soft)", justify="center")
    table.add_column("Interpretação Principal", style="dim")

    for c, a, p, pvals, concl in tests:
        table.add_row(c, a, p, pvals, concl)

    console.print(table)
    console.print("[dim]* indica diferença estatisticamente significativa ao nível bilateral exato α = 0.05.[/dim]\n")


def print_insights():
    console.rule("[bold green]7. PRINCIPAIS CONCLUSÕES E INSIGHTS PARA A MONOGRAFIA / ARTIGO[/bold green]")
    insights = (
        "[bold cyan]1. Eficácia dos Métodos vs Baseline Real:[/bold cyan]\n"
        "   Todos os métodos superaram amplamente o horário praticado em 2026: reduziram hard de 15 para 4-5, "
        "déficit de 48 para 28-30 e o soft de 3.000 para < 2.000.\n\n"
        "[bold cyan]2. Otimização Conjunta (E3) vs Sequenciamento (E1 e E2):[/bold cyan]\n"
        "   - Otimizar em conjunto (E3) é o único cenário que atinge com regularidade os dois pisos estruturais simultaneamente (Hard 4 e Déficit 28).\n"
        "   - O sequenciamento custa pelo menos +2 de déficit mediano.\n"
        "   - O cenário E2 (SI primeiro) é o mais desfavorável: induz 1 conflito curricular inevitável em CC (Hard sobe para 5 em 100% dos métodos).\n\n"
        "[bold cyan]3. Desempenho Relativo dos Algoritmos:[/bold cyan]\n"
        "   - [bold white]sa2 (próprio):[/bold white] Campeão em robustez lexicográfica. Garante 100% das 10 sementes no piso estrutural de Hard (4) e Déficit (28) em E3.\n"
        "   - [bold white]sa_pyoptframe (nativo):[/bold white] Campeão em qualidade do Soft Total (mediana 1.898 em E3), atingindo o piso de déficit em 9 das 10 sementes com menos avaliações (~60k).\n"
        "   - [bold white]VNS (próprio):[/bold white] Excelente refinamento de critérios suaves (Soft 1.939), mas não zera o déficit da carga anual com a mesma consistência dos SAs.\n"
        "   - [bold white]ILSLevels (pyoptframe):[/bold white] Nitidamente superior ao ILS próprio, demonstrando a eficácia da perturbação por níveis do pyoptframe."
    )
    console.print(Panel(insights, border_style="green", box=box.ROUNDED))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cenario", choices=["E1", "E2", "E3"], default="E3", help="Cenário principal em destaque")
    args = parser.parse_args()

    data = load_all_data()
    if not data:
        console.print("[red]Nenhum dado encontrado em dados/processados/experimento_oficial_2026/[/red]")
        return

    print_header()
    print_scenarios_comparison(data)
    if args.cenario in data:
        print_scenario_detail(data[args.cenario], args.cenario)
        print_soft_breakdown(data[args.cenario], args.cenario)
        print_ascii_bars(data[args.cenario], args.cenario)
        print_convergence_ascii(args.cenario)
    print_paired_comparison()
    print_insights()


if __name__ == "__main__":
    main()
