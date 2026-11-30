"""Gera gráficos SVG para o README a partir dos lotes oficiais de 2026.

Lê diretamente os artefatos versionados em
``dados/processados/experimento_oficial_2026/{e3,e1,e2}_completo/`` e gera três
figuras em ``docs/figuras/`` sem depender de bibliotecas externas de plotagem:

- ``e3_ganho_sobre_real.svg``: comparação de horário real, partida gulosa e os
  cinco algoritmos no cenário conjunto (E3), nos três níveis lexicográficos.
- ``e3_convergencia_soft.svg``: evolução mediana de ``soft_total`` ao longo das
  avaliações em E3 (lido de ``convergencia_soft_total.csv``).
- ``cenarios_e3_e1_e2.svg``: impacto do sequenciamento (E3 conjunto vs. E1 CC→SI
  vs. E2 SI→CC) no déficit H12 e nas violações hard medianas.

Uso:
    python scripts/generate_readme_charts_2026.py
"""

from __future__ import annotations

import csv
import html
import json
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = ROOT / "dados" / "processados" / "experimento_oficial_2026"
OUT_DIR = ROOT / "docs" / "figuras"

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

ALGO_ORDER = ("sa2", "sa_pyoptframe", "vns", "ils_pyoptframe", "ils")
ALGO_LABELS = {
    "sa2": "SA (sa2)",
    "sa_pyoptframe": "BasicSA (pyoptframe)",
    "vns": "VNS",
    "ils_pyoptframe": "ILSLevels (pyoptframe)",
    "ils": "ILS",
}
ALGO_SHORT = {
    "sa2": "sa2",
    "sa_pyoptframe": "BasicSA",
    "vns": "VNS",
    "ils_pyoptframe": "ILSLevels",
    "ils": "ILS",
}
ALGO_COLORS = {
    "sa2": "#1d4ed8",            # azul
    "sa_pyoptframe": "#059669",  # verde esmeralda
    "vns": "#d97706",            # âmbar
    "ils_pyoptframe": "#7c3aed", # roxo
    "ils": "#dc2626",            # vermelho
}
SCENARIO_COLORS = {
    "E3": "#059669",  # conjunto
    "E1": "#2563eb",  # CC -> SI
    "E2": "#d97706",  # SI -> CC
}


def esc(text: str) -> str:
    return html.escape(str(text))


def fmt_num(value: float, decimals: int = 1) -> str:
    if decimals == 0 or abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.{decimals}f}"


def load_results(label: str) -> dict[str, dict[str, float]]:
    path = EXP_DIR / label / "resultados.csv"
    grouped: dict[str, list[dict[str, str]]] = {}
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            grouped.setdefault(row["algoritmo"], []).append(row)
    medians: dict[str, dict[str, float]] = {}
    for algo, rows in grouped.items():
        medians[algo] = {
            "hard": statistics.median(float(r["hard"]) for r in rows),
            "deficit": statistics.median(float(r["deficit_carga_anual"]) for r in rows),
            "excesso": statistics.median(float(r["excesso_capacidade"]) for r in rows),
            "soft": statistics.median(float(r["soft_total"]) for r in rows),
            "h8_cc": statistics.median(float(r["h8_cc"]) for r in rows),
            "h8_si": statistics.median(float(r["h8_si"]) for r in rows),
        }
    return medians


def load_baselines(label: str = "e3_completo") -> tuple[dict[str, float], dict[str, float], dict[str, float]]:
    payload = json.loads((EXP_DIR / label / "execucoes.json").read_text(encoding="utf-8"))
    pisos = {
        "hard": float(payload["pisos"]["hard"]),
        "deficit": float(payload["pisos"]["deficit_carga_anual"]),
    }
    real_obj = payload["horario_real"]["objetivo"]
    guloso_obj = payload["guloso"]["objetivo"]
    real = {"hard": float(real_obj[0]), "deficit": float(real_obj[1]), "soft": float(real_obj[3])}
    guloso = {"hard": float(guloso_obj[0]), "deficit": float(guloso_obj[1]), "soft": float(guloso_obj[3])}
    return pisos, real, guloso


def svg_header(width: int, height: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{esc(title)}">',
        f'  <title>{esc(title)}</title>',
        '  <defs>',
        f'    <style>text {{ font-family: {FONT}; }}</style>',
        '  </defs>',
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="#ffffff" stroke="#e2e8f0"/>',
        f'  <text x="28" y="34" font-size="17" font-weight="700" fill="#0f172a">{esc(title)}</text>',
        f'  <text x="28" y="54" font-size="12" fill="#475569">{esc(subtitle)}</text>',
    ]


def build_e3_gain_svg(e3: dict[str, dict[str, float]], pisos: dict[str, float],
                      real: dict[str, float], guloso: dict[str, float]) -> str:
    width, height = 980, 390
    lines = svg_header(
        width,
        height,
        "Cenário conjunto (E3): ganho sobre o horário real observado",
        "Medianas de 10 sementes (instância oficial de 2026) nos três níveis lexicográficos — menor é melhor.",
    )

    items = [
        ("Real", real, "#64748b"),
        ("Guloso", guloso, "#94a3b8"),
        ("sa2", e3["sa2"], ALGO_COLORS["sa2"]),
        ("BasicSA", e3["sa_pyoptframe"], ALGO_COLORS["sa_pyoptframe"]),
        ("VNS", e3["vns"], ALGO_COLORS["vns"]),
        ("ILSLevels", e3["ils_pyoptframe"], ALGO_COLORS["ils_pyoptframe"]),
        ("ILS", e3["ils"], ALGO_COLORS["ils"]),
    ]

    panels = [
        ("1. Violações Hard (piso = 4)", "hard", 16.5, pisos["hard"], 1, [0, 4, 8, 12, 16]),
        ("2. Déficit anual H12 (piso = 28)", "deficit", 52.0, pisos["deficit"], 0, [0, 10, 20, 28, 40, 50]),
        ("3. Qualidade (Soft total)", "soft", 3.3, None, 3, [0.0, 1.0, 2.0, 3.0]),
    ]

    margin_top = 96
    plot_h = 205
    panel_w = 290
    panel_gap = 26
    left_start = 42

    for idx, (ptitle, key, ymax, floor_val, dec, ticks) in enumerate(panels):
        px = left_start + idx * (panel_w + panel_gap)
        py = margin_top

        lines.append(f'  <text x="{px + panel_w / 2:.1f}" y="{py - 14}" text-anchor="middle" font-size="13.5" font-weight="600" fill="#1e293b">{esc(ptitle)}</text>')

        # Gridlines and y-axis labels
        for t in ticks:
            ty = py + plot_h - (t / ymax) * plot_h
            lines.append(f'  <line x1="{px}" y1="{ty:.1f}" x2="{px + panel_w}" y2="{ty:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
            t_lbl = fmt_num(t, 1 if key == "soft" else 0)
            lines.append(f'  <text x="{px - 6}" y="{ty + 3.5:.1f}" text-anchor="end" font-size="10.5" fill="#64748b">{t_lbl}</text>')

        # Axis baseline
        lines.append(f'  <line x1="{px}" y1="{py + plot_h}" x2="{px + panel_w}" y2="{py + plot_h}" stroke="#94a3b8" stroke-width="1.2"/>')

        # Bars
        slot_w = panel_w / len(items)
        bar_w = slot_w * 0.64
        for j, (label, data, color) in enumerate(items):
            val = data[key]
            bh = (val / ymax) * plot_h
            bx = px + j * slot_w + (slot_w - bar_w) / 2
            by = py + plot_h - bh
            lines.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" fill="{color}"/>')
            val_txt = fmt_num(val, dec) if key != "soft" else f"{val:.2f}"
            lines.append(f'  <text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" font-size="10" font-weight="600" fill="#0f172a">{val_txt}</text>')
            lx = bx + bar_w / 2
            ly = py + plot_h + 15
            lines.append(f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="end" transform="rotate(-32 {lx:.1f} {ly:.1f})" font-size="10.5" fill="#334155">{esc(label)}</text>')

        # Floor line on top of bars (sem texto sobrepondo valores)
        if floor_val is not None:
            fy = py + plot_h - (floor_val / ymax) * plot_h
            lines.append(f'  <line x1="{px}" y1="{fy:.1f}" x2="{px + panel_w}" y2="{fy:.1f}" stroke="#0f172a" stroke-width="1.3" stroke-dasharray="5,4"/>')

    lines.append(
        '  <text x="28" y="372" font-size="10.5" fill="#64748b">'
        'Linha tracejada: piso estrutural. Excesso de capacidade (H10) = 0 na mediana em todos os métodos. '
        'Fonte: e3_completo/{resultados.csv,execucoes.json}.'
        '</text>'
    )
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def build_convergence_svg() -> str:
    path = EXP_DIR / "e3_completo" / "convergencia_soft_total.csv"
    rows: list[dict[str, float]] = []
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            ev = int(row["avaliacoes"])
            if ev > 100000:
                continue
            entry = {"avaliacoes": float(ev)}
            for algo in ALGO_ORDER:
                entry[algo] = float(row[algo])
            rows.append(entry)

    width, height = 980, 410
    lines = svg_header(
        width,
        height,
        "Convergência mediana de soft_total no cenário conjunto (E3)",
        "Acompanhamento de 5.000 a 100.000 avaliações (10 sementes). O pico inicial em sa2/BasicSA reflete a fase de redução do déficit H12.",
    )

    left, top, plot_w, plot_h = 68, 92, 680, 235
    xmin, xmax = 0.0, 100000.0
    ymin, ymax = 1.8, 3.9

    def sx(x: float) -> float:
        return left + ((x - xmin) / (xmax - xmin)) * plot_w

    def sy(y: float) -> float:
        return top + plot_h - ((y - ymin) / (ymax - ymin)) * plot_h

    # Grid Y
    for ytick in (1.8, 2.2, 2.6, 3.0, 3.4, 3.8):
        yy = sy(ytick)
        lines.append(f'  <line x1="{left}" y1="{yy:.1f}" x2="{left + plot_w}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        lines.append(f'  <text x="{left - 10}" y="{yy + 4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{ytick:.1f}</text>')

    # Grid X
    for xtick in range(0, 100001, 20000):
        xx = sx(xtick)
        lines.append(f'  <line x1="{xx:.1f}" y1="{top}" x2="{xx:.1f}" y2="{top + plot_h}" stroke="#f1f5f9" stroke-width="1"/>')
        lbl = f"{xtick // 1000}k" if xtick > 0 else "0"
        lines.append(f'  <text x="{xx:.1f}" y="{top + plot_h + 18}" text-anchor="middle" font-size="11" fill="#64748b">{lbl}</text>')

    # Axes
    lines.append(f'  <line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#94a3b8" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#94a3b8" stroke-width="1.2"/>')
    lines.append(f'  <text x="{left + plot_w / 2:.1f}" y="{top + plot_h + 38}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#334155">Avaliações da função objetivo</text>')
    lines.append(f'  <text x="20" y="{top + plot_h / 2:.1f}" text-anchor="middle" transform="rotate(-90 20 {top + plot_h / 2:.1f})" font-size="11.5" font-weight="600" fill="#334155">soft_total (mediana)</text>')

    # Reference line: greedy start (2.264)
    gy = sy(2.263534)
    lines.append(f'  <line x1="{left}" y1="{gy:.1f}" x2="{left + plot_w}" y2="{gy:.1f}" stroke="#94a3b8" stroke-width="1.3" stroke-dasharray="4,4"/>')

    # Curves
    dashes = {
        "sa2": "",
        "sa_pyoptframe": "",
        "vns": "6,3",
        "ils_pyoptframe": "6,3",
        "ils": "2,3",
    }
    for algo in ALGO_ORDER:
        pts = " ".join(f"{sx(r['avaliacoes']):.1f},{sy(r[algo]):.1f}" for r in rows)
        dash_attr = f' stroke-dasharray="{dashes[algo]}"' if dashes[algo] else ""
        lines.append(f'  <polyline fill="none" stroke="{ALGO_COLORS[algo]}" stroke-width="2.4"{dash_attr} points="{pts}"/>')
        last = rows[-1]
        lines.append(f'  <circle cx="{sx(last["avaliacoes"]):.1f}" cy="{sy(last[algo]):.1f}" r="3.5" fill="{ALGO_COLORS[algo]}"/>')

    # Legend box on the right
    lx = left + plot_w + 22
    ly = top + 10
    lines.append(f'  <rect x="{lx - 10}" y="{ly - 14}" width="206" height="196" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append(f'  <text x="{lx}" y="{ly + 2}" font-size="12" font-weight="700" fill="#0f172a">Algoritmos (E3)</text>')
    for idx, algo in enumerate(ALGO_ORDER):
        ry = ly + 26 + idx * 26
        dash_attr = f' stroke-dasharray="{dashes[algo]}"' if dashes[algo] else ""
        lines.append(f'  <line x1="{lx}" y1="{ry}" x2="{lx + 24}" y2="{ry}" stroke="{ALGO_COLORS[algo]}" stroke-width="2.6"{dash_attr}/>')
        lines.append(f'  <text x="{lx + 32}" y="{ry + 4}" font-size="11.5" fill="#1e293b">{esc(ALGO_LABELS[algo])}</text>')
    # Greedy reference in legend
    ry = ly + 26 + len(ALGO_ORDER) * 26 + 2
    lines.append(f'  <line x1="{lx}" y1="{ry}" x2="{lx + 24}" y2="{ry}" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="4,4"/>')
    lines.append(f'  <text x="{lx + 32}" y="{ry + 4}" font-size="11.5" fill="#475569">Partida gulosa (2,264)</text>')

    # Footnote about checkpoints
    lines.append(
        '  <text x="28" y="392" font-size="10.5" fill="#64748b">'
        'Fonte: dados/processados/experimento_oficial_2026/e3_completo/convergencia_soft_total.csv. '
        'Métodos nativos (BasicSA/ILSLevels) param por tempo e prolongam o último checkpoint.'
        '</text>'
    )
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def build_scenarios_svg(e3: dict[str, dict[str, float]], e1: dict[str, dict[str, float]],
                        e2: dict[str, dict[str, float]], pisos: dict[str, float]) -> str:
    width, height = 980, 390
    lines = svg_header(
        width,
        height,
        "Efeito do sequenciamento entre cursos: E3 (conjunto) vs. E1 (CC→SI) vs. E2 (SI→CC)",
        "Medianas de 10 sementes. Sequenciar custa +2 de déficit H12 nos dois SA e +1 conflito curricular mediano na ordem SI→CC.",
    )

    data_by_scn = {"E3": e3, "E1": e1, "E2": e2}
    scn_order = ("E3", "E1", "E2")

    # Legend top
    legend_items = [
        ("E3", "E3 — Conjunto"),
        ("E1", "E1 — CC antes de SI"),
        ("E2", "E2 — SI antes de CC"),
    ]
    lx = 340
    for code, lbl in legend_items:
        lines.append(f'  <rect x="{lx}" y="68" width="12" height="12" rx="2.5" fill="{SCENARIO_COLORS[code]}"/>')
        lines.append(f'  <text x="{lx + 17}" y="78" font-size="11.5" font-weight="600" fill="#1e293b">{esc(lbl)}</text>')
        lx += 148
    lines.append(f'  <line x1="{lx}" y1="74" x2="{lx + 22}" y2="74" stroke="#0f172a" stroke-width="1.5" stroke-dasharray="5,4"/>')
    lines.append(f'  <text x="{lx + 28}" y="78" font-size="11.5" font-weight="600" fill="#1e293b">Piso estrutural</text>')

    panels = [
        ("Déficit anual de carga docente H12 (piso = 28)", "deficit", 26.0, 33.0, pisos["deficit"], [26, 28, 30, 32]),
        ("Violações Hard — H8 curricular (piso = 4)", "hard", 0.0, 6.0, pisos["hard"], [0, 1, 2, 3, 4, 5, 6]),
    ]

    margin_top = 116
    plot_h = 195
    panel_w = 420
    panel_gap = 64
    left_start = 48

    for idx, (ptitle, key, ymin, ymax, floor_val, ticks) in enumerate(panels):
        px = left_start + idx * (panel_w + panel_gap)
        py = margin_top

        lines.append(f'  <text x="{px + panel_w / 2:.1f}" y="{py - 12}" text-anchor="middle" font-size="13.5" font-weight="600" fill="#1e293b">{esc(ptitle)}</text>')

        def sy(val: float) -> float:
            clamped = max(ymin, min(ymax, val))
            return py + plot_h - ((clamped - ymin) / (ymax - ymin)) * plot_h

        for t in ticks:
            ty = sy(t)
            lines.append(f'  <line x1="{px}" y1="{ty:.1f}" x2="{px + panel_w}" y2="{ty:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
            lines.append(f'  <text x="{px - 8}" y="{ty + 4:.1f}" text-anchor="end" font-size="10.5" fill="#64748b">{t}</text>')

        lines.append(f'  <line x1="{px}" y1="{py + plot_h}" x2="{px + panel_w}" y2="{py + plot_h}" stroke="#94a3b8" stroke-width="1.2"/>')

        group_w = panel_w / len(ALGO_ORDER)
        bar_w = (group_w * 0.72) / 3
        for g_idx, algo in enumerate(ALGO_ORDER):
            gx = px + g_idx * group_w + group_w * 0.14
            for s_idx, scn in enumerate(scn_order):
                val = data_by_scn[scn][algo][key]
                bx = gx + s_idx * bar_w
                by = sy(val)
                bh = (py + plot_h) - by
                lines.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w - 2:.1f}" height="{bh:.1f}" rx="2.5" fill="{SCENARIO_COLORS[scn]}"/>')
                lines.append(f'  <text x="{bx + (bar_w - 2) / 2:.1f}" y="{by - 5:.1f}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#0f172a">{fmt_num(val, 1)}</text>')
            cx = px + g_idx * group_w + group_w / 2
            lines.append(f'  <text x="{cx:.1f}" y="{py + plot_h + 18}" text-anchor="middle" font-size="11" font-weight="600" fill="#334155">{esc(ALGO_SHORT[algo])}</text>')

        # Floor line (sem caixa tampando barras)
        fy = sy(floor_val)
        lines.append(f'  <line x1="{px}" y1="{fy:.1f}" x2="{px + panel_w}" y2="{fy:.1f}" stroke="#0f172a" stroke-width="1.3" stroke-dasharray="5,4"/>')

    lines.append(
        '  <text x="28" y="372" font-size="10.5" fill="#64748b">'
        'Fonte: dados/processados/experimento_oficial_2026/{e3,e1,e2}_completo/resultados.csv '
        '(eixo do déficit iniciado em 26 para destacar a distância ao piso 28).'
        '</text>'
    )
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pisos, real, guloso = load_baselines("e3_completo")
    e3 = load_results("e3_completo")
    e1 = load_results("e1_completo")
    e2 = load_results("e2_completo")

    outputs = {
        OUT_DIR / "e3_ganho_sobre_real.svg": build_e3_gain_svg(e3, pisos, real, guloso),
        OUT_DIR / "e3_convergencia_soft.svg": build_convergence_svg(),
        OUT_DIR / "cenarios_e3_e1_e2.svg": build_scenarios_svg(e3, e1, e2, pisos),
    }
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
        print(f"Gerado: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
