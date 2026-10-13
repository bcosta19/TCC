# Experimento oficial 2026 — e2_completo

| Algoritmo | Execuções | Hard (mediana) | Acima do piso | H8 CC / SI | Déficit H12 | Excesso H10 | Soft total (mediana) | Avaliações | Segundos |
|---|---|---|---|---|---|---|---|---|---|
| ils | 10 | 5 | 1 | 1 / 4 | 31 (piso 28) | 5 | 2.125 | 100000 | 519 |
| ils_pyoptframe | 10 | 5 | 1 | 1 / 4 | 31 (piso 28) | 0 | 2.003 | 97329 | 446 |
| sa2 | 10 | 5 | 1 | 1 / 4 | 30 (piso 28) | 0 | 2.165 | 100000 | 446 |
| sa_pyoptframe | 10 | 5 | 1 | 1 / 4 | 30 (piso 28) | 0 | 1.845 | 67014 | 446 |
| vns | 10 | 5 | 1 | 1 / 4 | 31 (piso 28) | 0 | 1.921 | 100000 | 517 |

Horário real: hard 15, déficit 48, soft 3.000. Partida gulosa: hard 5, déficit 33, soft 2.264.

Comparação pareada por semente contra `sa2` (lexicográfica e Wilcoxon exato por nível):

- `ils`: `sa2` melhor em 6, pior em 4, empate em 0 de 10; hard p=1.000, deficit_carga_anual p=0.008, soft_total p=0.625
- `ils_pyoptframe`: `sa2` melhor em 7, pior em 3, empate em 0 de 10; hard p=1.000, deficit_carga_anual p=0.016, soft_total p=0.049
- `sa_pyoptframe`: `sa2` melhor em 7, pior em 3, empate em 0 de 10; hard p=0.625, deficit_carga_anual p=0.219, soft_total p=0.004
- `vns`: `sa2` melhor em 7, pior em 3, empate em 0 de 10; hard p=0.344, deficit_carga_anual p=0.008, soft_total p=0.010
