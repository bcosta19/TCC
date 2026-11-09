# Protocolo experimental da instância oficial de 2026 — 10/10/2026

Decidido pelo aluno em 10/10/2026, a partir da análise da calibração do SA.
Configuração: `dados/config_oficial_2026.json`. Execução:
`scripts/run_official_experiments_2026.py`.

## Problema encontrado no SA de v1–v3

A energia do SA de referência é escalar e lexicográfica:
`hard × 10⁹ + déficit H12 × 10⁶ + excesso H10 × 10³ + soft`. Com os parâmetros
do v3 (T₀ = 10⁶, resfriamento 0,997 por avaliação, 1500 avaliações), a
temperatura vai de 10⁶ a cerca de 1,1 × 10⁴. Medindo 400 movimentos aleatórios
na instância oficial, a probabilidade de aceitar uma piora mediana fica:

| Nível | Piora mediana | Aceitação no início | No fim |
|---|---|---|---|
| Soft (normalizado) | 0,011 | 100% | 100% |
| Excesso H10 | 10 alunos | 99% | 40% |
| Déficit H12 | 1 turma | 37% | 0% |
| Hard | 2 violações | 0% | 0% |

No nível soft, o SA era um passeio aleatório: toda piora era aceita, e a
melhora vinha só de guardar a melhor solução vista. Isso já valia para v1–v3,
porque na escala bruta as pioras soft (1 a 50) também eram desprezíveis diante
de T ≈ 10⁴. Explica, por exemplo, as janelas que pioraram de 46 para 123 no
v2. **Deve ser relatado como limitação dos experimentos exploratórios.** Além
disso, uma avaliação custa cerca de 3 ms, então 1500 avaliações são só 5 s de
busca.

## SA lexicográfico em duas fases (`sa2`)

- Um movimento é decidido pelo **primeiro nível que muda**, na ordem
  (hard, déficit de H12, excesso de H10, soft). Se melhora, é aceito. Se piora
  num nível recozido na fase, é aceito com probabilidade exp(−Δ/T). Se piora
  num nível não recozido, é rejeitado. **Hard nunca piora.** Uma piora no
  excesso de H10 é rejeitada quando ele é o primeiro nível que muda;
  pode ocorrer se a aceitação já tiver sido decidida em um nível anterior.
- **Fase 1** (20% do orçamento): recoze o déficit de H12; o soft fica na
  temperatura inicial da fase 2, para não virar um passeio aleatório.
- **Fase 2** (80%): recoze só o soft; rejeita pioras quando o primeiro
  nível que muda é hard, déficit ou excesso.
- **Calibração** no início de cada execução: 200 movimentos aleatórios a
  partir da solução inicial. Para cada nível recozido, T₀ aceita a piora
  mediana com 50% de probabilidade e T_f com 1%: T = mediana / ln(1/χ). O
  resfriamento é geométrico entre T₀ e T_f ao longo da fase. As amostras da
  calibração contam no orçamento.

## Demais escolhas

- **Partida:** a solução do guloso (determinística, calculada uma vez) para
  todos os algoritmos. O horário real é relatado como baseline.
- **Orçamento:** 100 mil avaliações por execução (cerca de 5 min), igual para
  todos os algoritmos. O BasicSA do OptFrame para por tempo e fica para depois.
- **Algoritmos:** `sa2`, ILS e VNS. O SA de v1–v3 (`sa`, parâmetros do v3)
  entra só como referência.
- **Sementes:** 3 de calibração (11, 22, 33), usadas só para ajustar e
  verificar, e 10 de avaliação (101 a 1010), usadas nos resultados do texto.
- **Análise:** comparação lexicográfica por semente e Wilcoxon pareado
  bilateral exato por nível (hard, déficit, soft). Os resultados são relatados
  em relação aos pisos estruturais (hard 4, déficit 28; lidos da instância) e ao horário real
  (soft normalizado = 3).
- Os cenários E1–E3 (CC antes de SI, SI antes de CC e conjunto) foram ligados
  ao executor em 12/10/2026; ver a seção "Cenários E1–E3" abaixo.

## Verificação inicial (sementes de calibração 11, 22, 33)

Resultados em `dados/processados/experimento_oficial_2026/verificacao_inicial`
(20 mil avaliações) e `.../verificacao_100k` (100 mil). Pisos lidos da
instância: hard 4 (espelho TCC00332 × TCC00354) e déficit de H12 28. Esse
piso foi corrigido nesta verificação: o matching creditava 1/k às turmas com
dois docentes, mas a política decidida é a integral.

| Orçamento | Algoritmo | Hard | Déficit | Excesso | Soft (mediana) |
|---|---|---|---|---|---|
| 20 mil | sa2 | 4 | 28 | 0 | 2,343 |
| 20 mil | VNS | 4 | 31 | 0 | 2,059 |
| 20 mil | ILS | 5 | 32 | 0 | 2,206 |
| 20 mil | SA de v1–v3 | 4 | 29 | **52** | 2,002 |
| 100 mil | sa2 | 4 | 28 | 0 | **1,863** |
| 100 mil | VNS | 4 | 30 | 0 | 1,941 |
| 100 mil | ILS | 4 | 31 | 0 | 2,045 |

Horário real: hard 15, déficit 48, soft 3,000. Partida gulosa: hard 5,
déficit 33, soft 2,264.

- O `sa2` vence ILS e VNS nas 3 sementes, pela comparação lexicográfica, nos
  dois orçamentos. Com 100 mil avaliações também tem o melhor soft mediano.
  Com 3 sementes nenhum Wilcoxon é significativo (o menor p possível é 0,25);
  isso fica para as 10 sementes de avaliação.
- Com 20 mil avaliações, o soft do `sa2` ficou pior que o da partida: a fase 2
  teve só 16 mil avaliações. Com 100 mil, ele recupera.
- O SA de v1–v3 superlota salas (excesso mediano de 52 alunos), como a
  análise da calibração previa. Não serve mais de referência.
- Calibração medida: piora mediana de 1 turma no déficit (T de 1,44 a 0,22) e
  de 0,013–0,018 no soft (T de cerca de 0,02 a 0,003). Na fase 2 são aceitos
  cerca de 18% dos movimentos.
- **Em todos os algoritmos**, janelas (46 → 16–27), rodízio e preferência
  melhoram, mas dias trabalhados piora (233 → 242–259). É efeito dos pesos
  iguais depois da normalização: 1 janela (1/46) vale cerca de 5× um dia
  (1/233). Se dias trabalhados importar mais, ajustar `PESOS_SOFT_OFICIAL`.
- Tempo: cerca de 11 min por execução de 100 mil avaliações com 9 processos
  em paralelo. O protocolo completo (3 algoritmos × 10 sementes) leva cerca de
  40 min por cenário.

## Inclusão do pyoptframe — 11/10/2026

Decidido pelo aluno em 11/10/2026: os experimentos finais também usam
métodos nativos do pyoptframe 5.1.0, a única versão publicada. Código em
`src/solve/optframe_adapter.py` e configuração em `dados/config_oficial_2026.json`.

- **`sa_pyoptframe`:** BasicSA nativo. T₀ e T_f são calibrados no nível soft
  como no `sa2`. Nessa escala, pioras de hard, déficit ou excesso (pesos 10⁹,
  10⁶ e 10³ na energia) quase nunca são aceitas. O resfriamento é planejado
  para levar T₀ a T_f no tempo disponível, pela vazão medida na calibração.
- **`ils_pyoptframe`:** ILSLevels nativo, com perturbação LPlus2 (nível l
  aplica l + 2 movimentos), descida aleatória RDM (30 tentativas sem melhora),
  100 iterações sem melhora por nível e nível máximo 3. O ILSLevels termina
  sozinho ao passar do nível máximo; enquanto houver tempo, é reiniciado a
  partir da melhor solução.
- **Orçamento:** parada por tempo. O valor de 650 s (duração mediana do `sa2`
  com 100 mil avaliações na verificação de 10/10, em outra máquina) ficou como
  reserva; desde 12/10 o executor roda em duas passadas e usa a **mediana do
  `sa2` medida no próprio lote**, na mesma máquina e com o mesmo número de
  processos. O número de avaliações feitas é registrado.
- **Fora do estudo:** BasicILS, BasicVNS, RVNS e GVNS do pyoptframe 5.1.0
  encerram o processo com falha de segmentação no código nativo. O VNS fica só
  na implementação própria.
- **Aleatoriedade:** a semente controla a vizinhança em Python; o gerador
  interno do motor não aceita semente. As execuções não são totalmente
  reprodutíveis.
- O motor copia a solução por `deepcopy` a cada passo (38 ms na instância
  oficial, cerca de 6 avaliações). O adaptador copia só o que os movimentos
  alteram (0,27 ms).

### Verificação (sementes de calibração 11, 22, 33)

Resultados em `dados/processados/experimento_oficial_2026/verificacao_pyoptframe`,
executados em outra máquina (4 processos) que a `verificacao_100k`.

| Algoritmo | Hard | Déficit | Soft (mediana) | Avaliações |
|---|---|---|---|---|
| `sa2` (próprio) | 4 | 28 | 1,863 | 100 mil |
| `sa_pyoptframe` | 4 | 28 | 2,262 | cerca de 67 mil |
| ILS próprio | 4 | 31 | 2,045 | 100 mil |
| `ils_pyoptframe` | 4 | 30 | 1,992 | cerca de 90 mil |
| VNS próprio | 4 | 30 | 1,941 | 100 mil |

- Pela comparação lexicográfica por semente, o `sa2` vence o
  `sa_pyoptframe` nas sementes 11 e 22 (soft melhor com hard e déficit
  iguais) e perde na 33 (déficit 29 contra 28). O `ils_pyoptframe` vence o ILS
  próprio nas sementes 22 e 33 e perde na 11 (hard 5).
- O `sa_pyoptframe` parou com T entre 0,005 e 0,0075, acima de T_f (cerca de
  0,003): a vazão da calibração (só avaliação) superestima a do motor (que
  também copia soluções). Ele terminou ainda aceitando pioras do soft, o que
  explica parte do soft pior. Corrigir a previsão antes das sementes de
  avaliação.
- Com 3 sementes nenhuma diferença pode ser significativa.

### Correção do resfriamento do `sa_pyoptframe` (11/10/2026)

A vazão passou a ser medida por uma sondagem do próprio BasicSA (2% do tempo,
a T₀ constante, descartada), e T_f é planejada para 75% das avaliações
previstas; depois disso o BasicSA segue resfriando abaixo de T_f. Resultados
em `dados/processados/experimento_oficial_2026/verificacao_pyoptframe_sa_v2`.

| Semente | Hard | Déficit | Soft | Avaliações | T final / T_f |
|---|---|---|---|---|---|
| 11 | 4 | 28 | 1,954 | 62 344 | 0,0028 / 0,0039 |
| 22 | 4 | 29 | 1,807 | 63 262 | 0,0020 / 0,0029 |
| 33 | 4 | 29 | 1,610 | 62 466 | 0,0014 / 0,0027 |

- Agora a busca termina abaixo de T_f nas três sementes.
- Soft mediano 1,807, melhor que o do `sa2` (1,863), mas déficit 29 em duas
  sementes. Pela comparação lexicográfica por semente, o `sa_pyoptframe` vence
  o `sa2` nas sementes 11 e 33 e perde na 22.
- No BasicSA o déficit só muda por movimentos que melhoram: não há fase que
  recoza o déficit, como a fase 1 do `sa2`. Isso pode explicar o déficit 29.
- Esta é a configuração para as 10 sementes de avaliação.

## Cenários E1–E3 e convergência — 12/10/2026

Fechamento do protocolo antes das sementes de avaliação. Código:
`src/solve/scenarios.py`, `scripts/run_official_experiments_2026.py` e
`scripts/plot_convergence_2026.py`.

- **Cenários** (`--cenario E1|E2|E3`, padrão E3): E1 otimiza primeiro as
  turmas que atendem CC, incluindo as compartilhadas (só os grupos de CC
  contam em H8 e as turmas exclusivas de SI ficam congeladas). Na segunda
  etapa, as duas grades ficam ativas em H8, mas só as turmas exclusivas de
  SI podem mudar; todas as turmas que atendem CC ficam congeladas.
  E2 é simétrico. As compartilhadas (`CC;SI`) são decisões físicas únicas,
  livres apenas na primeira etapa. Esta descrição corresponde ao código e
  aos manifestos dos lotes preservados; corrige a descrição anterior de que
  seriam livres nas duas etapas, sem alterar os experimentos.
  O orçamento é dividido meio a meio (`cenarios.fracao_etapa1 = 0,5`):
  50 mil avaliações por etapa nos algoritmos de referência e metade do
  tempo por etapa nos nativos.
- **Tempo dos nativos:** cada lote roda em duas passadas — primeiro os
  algoritmos com orçamento por avaliações, depois os do pyoptframe com
  `segundos` = mediana das durações do `sa2` naquele lote. Assim o orçamento
  por tempo é medido na mesma máquina, com a mesma carga e o mesmo número de
  processos dos métodos de referência; o `execucoes.json` registra o valor e
  a origem.
- **Convergência:** todos os algoritmos (próprios e nativos) gravam
  `progress`: o melhor-até-agora a cada 5 mil avaliações, com
  `avaliacoes`, `score`, `hard_violations`, `deficit_carga_anual`,
  `excesso_capacidade` e `soft_total`. Nos nativos o motor não expõe a
  curva; o melhor-até-agora é acompanhado no avaliador, e as avaliações de
  calibração/sondagem contam no eixo, como no `sa2`.
- **Curvas:** `scripts/plot_convergence_2026.py --rotulo <lote>` escreve, na
  pasta do lote, `convergencia_<metrica>.csv` (mediana entre sementes numa
  grade de avaliações) e `convergencia_<metrica>.tex` (coordenadas prontas
  para um `axis` do pgfplots).
- **Validação de turmas externas:** as 38 turmas de referência externa da
  instância não têm professor nem sala do IC por construção; a validação
  passou a tratá-las como plano de fundo fixo (qualquer alteração é
  rejeitada), em vez de exigir professor.
- **Ambiente registrado:** cada `execucoes.json` passa a gravar CPU, memória,
  SO, versões de Python e do pyoptframe, número de processos e o hash do
  commit.
- **Limpeza:** os formulários de inscrição assinados continuam fora do Git.

### Execução das sementes de avaliação

| Cenário | Rótulo | Algoritmos | Sementes | Estado |
|---|---|---|---|---|
| E3 | `e3_completo` | sa2, ils, vns, sa_pyoptframe, ils_pyoptframe | 101–1010 | concluído 12/10 |
| E1 | `e1_completo` | idem | 101–1010 | concluído 12/10 |
| E2 | `e2_completo` | idem | 101–1010 | concluído 12/10 |

Saídas em `dados/processados/experimento_oficial_2026/<rótulo>/`:
`resultados.csv`, `execucoes.json`, `resumo.md` e as curvas de convergência.

Resumo das medianas (nível hard / déficit H12 / suave; piso = 4 / 28):

- **E3**: sa2 (4, 28, 2.126), sa_pyoptframe (4, 28, 1.898 com ~60 mil aval.,
  470 s), vns (4, 30, 1.939), ils_pyoptframe (4, 29, 2.020), ils (4.5, 30,
  2.232). Baseline: (15, 48, 3.000); guloso: (5, 33, 2.264).
- **E1**: sa2 (4, 30, 2.195), sa_pyoptframe (4, 30, 1.929); ILS e VNS com
  hard 5 na mediana.
- **E2**: todos com hard 5 na mediana (conflito extra em CC) e déficit 30–31.

Leituras: os dois SA atingem os pisos com regularidade só em E3. Para esses
dois métodos, sequenciar custa +2 de déficit mediano e, na ordem SI→CC,
+1 conflito curricular na mediana. Isso não é uma diferença uniforme para
todos os algoritmos nem uma garantia para outras instâncias.
