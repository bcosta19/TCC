#!/usr/bin/env python3
"""Gera gráfico comparativo Antes (Horário Real) × Partida Gulosa × Otimizado (E3)
com detalhamento das violações hard (H1 + H8).

Exporta versões em PDF (vetorial, para LaTeX) e PNG (alta resolução, para slides)
em `documento/figuras/` e `artigo/figuras/`.
"""

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
OUT_DIRS = [
    ROOT / "documento" / "figuras",
    ROOT / "artigo" / "figuras",
]
BASENAME = "antes_depois_e3"

# Paleta inspirada em Okabe-Ito (segura para daltonismo e impressão)
C_REAL = "#C94A4A"
C_REAL_H1 = "#8B1E1E"   # conflito de sala (H1) empilhado sobre H8
C_GULOSO = "#E69F00"
C_OTIM = "#1B6CA8"
C_FLOOR = "#2E7D32"

W, H = 1120, 495
FONT = "DejaVu Sans, Liberation Sans, Arial, sans-serif"


def build_svg() -> str:
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
        f'<text x="{W/2}" y="36" text-anchor="middle" font-family="{FONT}" font-size="19" font-weight="700" fill="#1A1A1A">'
        'Comparação: Horário Real (Coordenação 2026) × Partida Gulosa × Otimizado (E3)</text>',
        f'<text x="{W/2}" y="58" text-anchor="middle" font-family="{FONT}" font-size="12.5" fill="#555555">'
        'Avaliação sob os critérios formalizados do modelo — mediana de 10 execuções do BasicSA (pyoptframe)</text>',
    ]

    # Legenda superior
    leg_y = 86
    leg_items = [
        (210, C_REAL, "Horário Real (2026)"),
        (410, C_GULOSO, "Partida Gulosa"),
        (580, C_OTIM, "Otimizado (SA)"),
        (745, C_FLOOR, "Piso estrutural"),
    ]
    for lx, color, text in leg_items:
        if color == C_FLOOR:
            svg.append(
                f'<line x1="{lx}" y1="{leg_y - 4}" x2="{lx + 22}" y2="{leg_y - 4}" '
                f'stroke="{color}" stroke-width="2.2" stroke-dasharray="5,3"/>'
            )
            svg.append(f'<text x="{lx + 28}" y="{leg_y}" font-family="{FONT}" font-size="12.5" font-weight="600" fill="{color}">{text}</text>')
        else:
            svg.append(f'<rect x="{lx}" y="{leg_y - 11}" width="14" height="14" rx="2.5" fill="{color}"/>')
            svg.append(f'<text x="{lx + 21}" y="{leg_y}" font-family="{FONT}" font-size="12.5" font-weight="600" fill="#222222">{text}</text>')

    panel_w = 300
    panel_gap = 52
    left_margin = 62
    plot_top = 152
    plot_bottom = 394
    plot_h = plot_bottom - plot_top
    bar_w = 58
    bar_gap = 24
    x_labels = ["Real", "Guloso", "Otimizado"]
    total_bars_w = 3 * bar_w + 2 * bar_gap

    def draw_panel_frame(px, title, subtitle, ymax, yticks):
        cx = px + panel_w / 2
        svg.append(f'<text x="{cx}" y="{plot_top - 26}" text-anchor="middle" font-family="{FONT}" font-size="14.5" font-weight="700" fill="#1A1A1A">{title}</text>')
        svg.append(f'<text x="{cx}" y="{plot_top - 9}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#666666">{subtitle}</text>')
        for yt in yticks:
            y = plot_bottom - (yt / ymax) * plot_h
            stroke = "#CCCCCC" if yt == 0 else "#E9ECEF"
            sw = "1.2" if yt == 0 else "1"
            svg.append(f'<line x1="{px}" y1="{y:.1f}" x2="{px + panel_w}" y2="{y:.1f}" stroke="{stroke}" stroke-width="{sw}"/>')
            yt_str = f"{yt:.1f}".replace(".", ",") if isinstance(yt, float) else str(yt)
            svg.append(f'<text x="{px - 8}" y="{y + 4:.1f}" text-anchor="end" font-family="{FONT}" font-size="11" fill="#555555">{yt_str}</text>')
        svg.append(f'<line x1="{px}" y1="{plot_top}" x2="{px}" y2="{plot_bottom}" stroke="#CCCCCC" stroke-width="1.2"/>')

    # --- PAINEL 1: Violações Hard (H8 + H1) ---
    px1 = left_margin
    ymax1 = 18
    draw_panel_frame(px1, "Violações Hard (por tipo)", "Conflitos curriculares (H8) + sala (H1)", ymax1, [0, 4, 8, 12, 16])
    start_x1 = px1 + (panel_w - total_bars_w) / 2

    bx0 = start_x1
    bh_h8 = (12 / ymax1) * plot_h
    bh_h1 = (3 / ymax1) * plot_h
    by_h8 = plot_bottom - bh_h8
    by_h1 = by_h8 - bh_h1
    svg.append(f'<rect x="{bx0:.1f}" y="{by_h8:.1f}" width="{bar_w}" height="{bh_h8:.1f}" rx="3" fill="{C_REAL}"/>')
    svg.append(f'<rect x="{bx0:.1f}" y="{by_h1:.1f}" width="{bar_w}" height="{bh_h1:.1f}" rx="3" fill="{C_REAL_H1}"/>')
    svg.append(f'<text x="{bx0 + bar_w/2:.1f}" y="{by_h8 + bh_h8/2 + 4:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#FFFFFF">12 H8</text>')
    svg.append(f'<text x="{bx0 + bar_w/2:.1f}" y="{by_h1 + bh_h1/2 + 4:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="#FFFFFF">3 H1</text>')
    svg.append(f'<text x="{bx0 + bar_w/2:.1f}" y="{by_h1 - 7:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#1A1A1A">15</text>')

    bx1 = start_x1 + (bar_w + bar_gap)
    bh1 = (5 / ymax1) * plot_h
    by1 = plot_bottom - bh1
    svg.append(f'<rect x="{bx1:.1f}" y="{by1:.1f}" width="{bar_w}" height="{bh1:.1f}" rx="3" fill="{C_GULOSO}"/>')
    svg.append(f'<text x="{bx1 + bar_w/2:.1f}" y="{by1 + bh1/2 + 4:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#FFFFFF">5 H8</text>')
    svg.append(f'<text x="{bx1 + bar_w/2:.1f}" y="{by1 - 7:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#1A1A1A">5</text>')

    bx2 = start_x1 + 2 * (bar_w + bar_gap)
    bh2 = (4 / ymax1) * plot_h
    by2 = plot_bottom - bh2
    svg.append(f'<rect x="{bx2:.1f}" y="{by2:.1f}" width="{bar_w}" height="{bh2:.1f}" rx="3" fill="{C_OTIM}"/>')
    svg.append(f'<text x="{bx2 + bar_w/2:.1f}" y="{by2 + bh2/2 + 4:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#FFFFFF">4 H8</text>')
    svg.append(f'<text x="{bx2 + bar_w/2:.1f}" y="{by2 - 7:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#1A1A1A">4</text>')

    fy1 = plot_bottom - (4 / ymax1) * plot_h
    svg.append(f'<line x1="{px1}" y1="{fy1:.1f}" x2="{px1 + panel_w}" y2="{fy1:.1f}" stroke="{C_FLOOR}" stroke-width="1.8" stroke-dasharray="6,4"/>')

    ml_x = px1 + 132
    ml_y = plot_top + 14
    svg.append(f'<rect x="{ml_x}" y="{ml_y}" width="160" height="44" rx="4" fill="#F8F9FA" stroke="#E0E0E0" stroke-width="1"/>')
    svg.append(f'<rect x="{ml_x + 8}" y="{ml_y + 8}" width="10" height="10" rx="2" fill="{C_REAL_H1}"/>')
    svg.append(f'<text x="{ml_x + 23}" y="{ml_y + 17}" font-family="{FONT}" font-size="10" fill="#333333">H1: conflito de sala (3→0)</text>')
    svg.append(f'<rect x="{ml_x + 8}" y="{ml_y + 25}" width="10" height="10" rx="2" fill="{C_REAL}"/>')
    svg.append(f'<text x="{ml_x + 23}" y="{ml_y + 34}" font-family="{FONT}" font-size="10" fill="#333333">H8: curricular SI (12→4)</text>')

    for i, lbl in enumerate(x_labels):
        bx = start_x1 + i * (bar_w + bar_gap)
        svg.append(f'<text x="{bx + bar_w/2:.1f}" y="{plot_bottom + 20}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="600" fill="#333333">{lbl}</text>')

    # --- PAINEL 2: Déficit de Carga Anual (H12) ---
    px2 = left_margin + (panel_w + panel_gap)
    ymax2 = 56
    draw_panel_frame(px2, "Déficit de Carga Anual (H12)", "Aulas faltantes no mínimo anual", ymax2, [0, 14, 28, 42, 56])
    start_x2 = px2 + (panel_w - total_bars_w) / 2
    vals2 = [48, 33, 28]
    cols2 = [C_REAL, C_GULOSO, C_OTIM]
    subs2 = ["", "−31%", "piso"]

    for i, val in enumerate(vals2):
        bx = start_x2 + i * (bar_w + bar_gap)
        bh = (val / ymax2) * plot_h
        by = plot_bottom - bh
        svg.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh:.1f}" rx="3" fill="{cols2[i]}"/>')
        svg.append(f'<text x="{bx + bar_w/2:.1f}" y="{by - 7:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#1A1A1A">{val}</text>')
        if subs2[i]:
            svg.append(f'<text x="{bx + bar_w/2:.1f}" y="{by + 19:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="600" fill="#FFFFFF">{subs2[i]}</text>')
        svg.append(f'<text x="{bx + bar_w/2:.1f}" y="{plot_bottom + 20}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="600" fill="#333333">{x_labels[i]}</text>')

    fy2 = plot_bottom - (28 / ymax2) * plot_h
    svg.append(f'<line x1="{px2}" y1="{fy2:.1f}" x2="{px2 + panel_w}" y2="{fy2:.1f}" stroke="{C_FLOOR}" stroke-width="1.8" stroke-dasharray="6,4"/>')

    # --- PAINEL 3: Penalidade Soft Total ---
    px3 = left_margin + 2 * (panel_w + panel_gap)
    ymax3 = 3.6
    draw_panel_frame(px3, "Penalidade Soft Total", "Normalizada pelo horário real (3,000)", ymax3, [0.0, 1.0, 2.0, 3.0])
    start_x3 = px3 + (panel_w - total_bars_w) / 2
    vals3 = [3.000, 2.264, 1.898]
    lbls3 = ["3,000", "2,264", "1,898"]
    subs3 = ["ref.", "−24,5%", "−36,7%"]
    cols3 = [C_REAL, C_GULOSO, C_OTIM]

    for i, val in enumerate(vals3):
        bx = start_x3 + i * (bar_w + bar_gap)
        bh = (val / ymax3) * plot_h
        by = plot_bottom - bh
        svg.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh:.1f}" rx="3" fill="{cols3[i]}"/>')
        svg.append(f'<text x="{bx + bar_w/2:.1f}" y="{by - 7:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#1A1A1A">{lbls3[i]}</text>')
        svg.append(f'<text x="{bx + bar_w/2:.1f}" y="{by + 19:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="600" fill="#FFFFFF">{subs3[i]}</text>')
        svg.append(f'<text x="{bx + bar_w/2:.1f}" y="{plot_bottom + 20}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="600" fill="#333333">{x_labels[i]}</text>')

    # Rodapé
    svg.append(
        f'<text x="{left_margin}" y="{H - 36}" font-family="{FONT}" font-size="10.5" fill="#555555">'
        'Outras restrições hard (choque docente, recursos/lab, descanso e excesso de carga H10): 0 violações em todos os casos.</text>'
    )
    svg.append(
        f'<text x="{left_margin}" y="{H - 19}" font-family="{FONT}" font-size="10.5" fill="#666666">'
        'Destaques soft (Real → Otimizado): janelas docentes 46 → 18,5 (−60%); rodízio de semestre 38 → 26 (−32%); desperdício de capacidade 2.229 → 1.808 (−19%).</text>'
    )
    svg.append("</svg>")
    return "\n".join(svg)


def main() -> None:
    svg_content = build_svg()
    for out_dir in OUT_DIRS:
        out_dir.mkdir(parents=True, exist_ok=True)
        svg_path = out_dir / f"{BASENAME}.svg"
        png_path = out_dir / f"{BASENAME}.png"
        pdf_path = out_dir / f"{BASENAME}.pdf"
        svg_path.write_text(svg_content, encoding="utf-8")
        subprocess.run(["rsvg-convert", "-z", "2", str(svg_path), "-o", str(png_path)], check=True)
        subprocess.run(["rsvg-convert", "-f", "pdf", str(svg_path), "-o", str(pdf_path)], check=True)
        print(f"Gerado em {out_dir}: {BASENAME}.{{svg,png,pdf}}")


if __name__ == "__main__":
    main()
