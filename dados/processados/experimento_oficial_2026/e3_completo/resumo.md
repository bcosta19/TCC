# Experimento oficial 2026 — e3_completo

| Algoritmo | Execuções | Hard (mediana) | Acima do piso | H8 CC / SI | Déficit H12 | Excesso H10 | Soft total (mediana) | Avaliações | Segundos |
|---|---|---|---|---|---|---|---|---|---|
| ils | 10 | 4.5 | 0.5 | 0.5 / 4 | 30 (piso 28) | 0 | 2.232 | 100000 | 524 |
| ils_pyoptframe | 10 | 4 | 0 | 0 / 4 | 29 (piso 28) | 0 | 2.020 | 77788 | 470 |
| sa2 | 10 | 4 | 0 | 0 / 4 | 28 (piso 28) | 0 | 2.126 | 100000 | 470 |
| sa_pyoptframe | 10 | 4 | 0 | 0 / 4 | 28 (piso 28) | 0 | 1.898 | 60152 | 470 |
| vns | 10 | 4 | 0 | 0 / 4 | 30 (piso 28) | 0 | 1.939 | 100000 | 579 |

Horário real: hard 15, déficit 48, soft 3.000. Partida gulosa: hard 5, déficit 33, soft 2.264.

Comparação pareada por semente contra `sa2` (lexicográfica e Wilcoxon exato por nível):

- `ils`: `sa2` melhor em 10, pior em 0, empate em 0 de 10; hard p=0.062, deficit_carga_anual p=0.002, soft_total p=0.014
- `ils_pyoptframe`: `sa2` melhor em 10, pior em 0, empate em 0 de 10; hard p=0.125, deficit_carga_anual p=0.002, soft_total p=0.037
- `sa_pyoptframe`: `sa2` melhor em 4, pior em 6, empate em 0 de 10; hard p=1.000, deficit_carga_anual p=0.500, soft_total p=0.010
- `vns`: `sa2` melhor em 10, pior em 0, empate em 0 de 10; hard p=0.250, deficit_carga_anual p=0.004, soft_total p=0.004
