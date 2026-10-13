# Experimento oficial 2026 — e1_completo

| Algoritmo | Execuções | Hard (mediana) | Acima do piso | H8 CC / SI | Déficit H12 | Excesso H10 | Soft total (mediana) | Avaliações | Segundos |
|---|---|---|---|---|---|---|---|---|---|
| ils | 10 | 5 | 1 | 1 / 4 | 31 (piso 28) | 0 | 2.080 | 100000 | 586 |
| ils_pyoptframe | 10 | 4.5 | 0.5 | 0.5 / 4 | 31 (piso 28) | 0 | 1.949 | 115334 | 534 |
| sa2 | 10 | 4 | 0 | 0 / 4 | 30 (piso 28) | 0 | 2.195 | 100000 | 534 |
| sa_pyoptframe | 10 | 4 | 0 | 0 / 4 | 30 (piso 28) | 0 | 1.929 | 78646 | 534 |
| vns | 10 | 5 | 1 | 1 / 4 | 31.5 (piso 28) | 0 | 1.897 | 100000 | 515 |

Horário real: hard 15, déficit 48, soft 3.000. Partida gulosa: hard 5, déficit 33, soft 2.264.

Comparação pareada por semente contra `sa2` (lexicográfica e Wilcoxon exato por nível):

- `ils`: `sa2` melhor em 10, pior em 0, empate em 0 de 10; hard p=0.031, deficit_carga_anual p=0.016, soft_total p=0.049
- `ils_pyoptframe`: `sa2` melhor em 10, pior em 0, empate em 0 de 10; hard p=0.062, deficit_carga_anual p=0.016, soft_total p=0.010
- `sa_pyoptframe`: `sa2` melhor em 1, pior em 9, empate em 0 de 10; hard p=1.000, deficit_carga_anual p=1.000, soft_total p=0.002
- `vns`: `sa2` melhor em 9, pior em 1, empate em 0 de 10; hard p=0.031, deficit_carga_anual p=0.008, soft_total p=0.002
