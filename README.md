# TCC — Alocação de professores, horários e salas no IC/UFF

Trabalho de Conclusão de Curso em Ciência da Computação na Universidade Federal
Fluminense (UFF) sobre **meta-heurísticas aplicadas ao problema integrado de
alocação de professores, horários e salas de aula** no Instituto de Computação
(IC/UFF), utilizando referências em Python e integração nativa com o
[pyoptframe](https://github.com/optframe/pyoptframe-dev).

## Sobre o trabalho

O problema é modelado como uma variante anual de *Curriculum-Based Course
Timetabling* (CB-CTT) abrangendo simultaneamente as grades de **Ciência da
Computação (CC)** e **Sistemas de Informação (SI)**, que compartilham docentes,
salas e turmas (64 códigos em comum). O critério de distância entre salas foi
retirado do escopo em 10/08/2026.

- **Instância oficial de 2026:** **217 turmas** (107 com horário flexível, 177
  com docente a escolher), **63 docentes**, **22 salas** e **16 grupos
  curriculares**, construída a partir dos quadros reais de 2026/1 e 2026/2,
  coleta pública do Quadro de Horários e tabelas de revisão humana.
- **Avaliação lexicográfica em quatro níveis:** (1) violações fortes (*hard*,
  com piso estrutural **4** por choques fixos em SI); (2) déficit de carga
  anual docente H12 (mínimo de 3 obrigatórias/ano, piso estrutural **28**);
  (3) excesso de capacidade de sala H10; e (4) soma normalizada dos critérios
  suaves (*soft*: dias trabalhados, janelas, desperdício de capacidade, rodízio
  entre semestres e preferência docente priorizada).
- **Meta-heurísticas comparadas:** partida gulosa comum seguida de três buscas
  de referência em Python — Simulated Annealing lexicográfico em duas fases
  (`sa2`), Iterated Local Search (`ils`) e Variable Neighborhood Search (`vns`),
  com 100.000 avaliações — e dois métodos nativos do **pyoptframe 5.1.0** —
  `BasicSA` (`sa_pyoptframe`) e `ILSLevels` (`ils_pyoptframe`), com parada pelo
  tempo mediano do `sa2` no próprio lote (BasicILS e os VNS nativos falharam em
  código nativo e ficaram fora do estudo).
- **Cenários de coordenação entre cursos:** **E3** (otimização conjunta de CC e
  SI), **E1** (otimiza CC, congela turmas compartilhadas e depois otimiza SI) e
  **E2** (SI antes de CC), com 10 sementes de avaliação independentes das 3
  sementes de calibração e teste de Wilcoxon pareado exato.
- **Transparência sobre dados provisórios:** a instância oficial de 2026 é
  tecnicamente pronta para experimentos com as hipóteses provisórias **HP3–HP7**
  documentadas em [`anotacoes/hipoteses_provisorias_2026_10_10.md`](anotacoes/hipoteses_provisorias_2026_10_10.md);
  prontidão técnica não equivale a validação institucional definitiva.

---

## Principais resultados (Experimento oficial de 2026)

Todos os números abaixo vêm diretamente dos lotes versionados em
`dados/processados/experimento_oficial_2026/` (`e3_completo`, `e1_completo` e
`e2_completo`, 5 algoritmos × 10 sementes por cenário).

### 1. Cenário conjunto (E3) vs. horário real observado

| Método | Hard (piso 4) | H8 CC / SI | Déficit H12 (piso 28) | Excesso H10 | Soft total (mediana) | Avaliações | Tempo mediano |
|---|---:|---:|---:|---:|---:|---:|---:|
| Horário real observado | 15 | 0 / 12 | 48 | 0 | 3,000 | — | — |
| Partida gulosa | 5 | 1 / 4 | 33 | 0 | 2,264 | 3.186 | — |
| `sa2` (SA lexicográfico) | **4** | **0 / 4** | **28** | **0** | 2,126 | 100.000 | 470 s |
| `sa_pyoptframe` (BasicSA) | **4** | **0 / 4** | **28** | **0** | **1,898** | 60.152 | 470 s |
| `vns` (Python) | **4** | **0 / 4** | 30 | **0** | 1,939 | 100.000 | 579 s |
| `ils_pyoptframe` (ILSLevels) | **4** | **0 / 4** | 29 | **0** | 2,020 | 77.788 | 470 s |
| `ils` (Python) | 4,5 | 0,5 / 4 | 30 | **0** | 2,232 | 100.000 | 524 s |

![Ganho sobre o horário real no cenário conjunto E3](docs/figuras/e3_ganho_sobre_real.svg)

No cenário conjunto (E3), tanto `sa2` quanto `sa_pyoptframe` atingem os **dois
pisos estruturais simultaneamente** (Hard = 4, reduzindo os 15 conflitos do
horário real, e Déficit H12 = 28, ante 48 no real), além de reduzirem a
penalidade suave em cerca de 29% (`sa2`) a 37% (`sa_pyoptframe`). Na comparação
pareada lexicográfica em E3, `sa2` supera `ils`, `ils_pyoptframe` e `vns` em
10/10 sementes (Wilcoxon no déficit H12: *p* = 0,002 a 0,004), enquanto
`sa_pyoptframe` vence `sa2` em 6/10 sementes no desempate suave (*p* = 0,010).

![Curva de convergência de soft_total no cenário E3](docs/figuras/e3_convergencia_soft.svg)

### 2. O custo de otimizar um curso antes do outro (E3 vs. E1 vs. E2)

| Algoritmo | E3 (Conjunto) — Hard / H12 / Soft | E1 (CC → SI) — Hard / H12 / Soft | E2 (SI → CC) — Hard / H12 / Soft |
|---|---|---|---|
| `sa2` | **4** / **28** / 2,126 | **4** / 30 / 2,195 | 5 / 30 / 2,165 |
| `sa_pyoptframe` | **4** / **28** / **1,898** | **4** / 30 / 1,929 | 5 / 30 / 1,845 |
| `vns` | **4** / 30 / 1,939 | 5 / 31,5 / 1,897 | 5 / 31 / 1,921 |
| `ils_pyoptframe` | **4** / 29 / 2,020 | 4,5 / 31 / 1,949 | 5 / 31 / 2,003 |
| `ils` | 4,5 / 30 / 2,232 | 5 / 31 / 2,080 | 5 / 31 / 2,125 |

![Comparação entre cenários E3, E1 e E2](docs/figuras/cenarios_e3_e1_e2.svg)

Otimizar os dois cursos separadamente degrada os níveis prioritários: para os
dois métodos de SA, sequenciar custa **+2 unidades de déficit anual H12** na
mediana (de 28 para 30) e, na ordem SI → CC (E2), acrescenta **+1 conflito
curricular mediano** em CC (Hard sobe de 4 para 5).

---

## Como verificar e reproduzir os experimentos

### Nível 1 — Auditoria direta (sem executar código)

Todos os artefatos necessários para conferir os números da monografia e do
artigo estão versionados:

- Protocolo e parâmetros oficiais:
  [`anotacoes/protocolo_experimental_2026_10_10.md`](anotacoes/protocolo_experimental_2026_10_10.md)
  e [`dados/config_oficial_2026.json`](dados/config_oficial_2026.json)
- Resultados oficiais completos (resumo, CSV por semente, metadados de máquina e curvas):
  - **E3 (conjunto):** [`resumo.md`](dados/processados/experimento_oficial_2026/e3_completo/resumo.md) · [`resultados.csv`](dados/processados/experimento_oficial_2026/e3_completo/resultados.csv) · [`execucoes.json`](dados/processados/experimento_oficial_2026/e3_completo/execucoes.json)
  - **E1 (CC → SI):** [`resumo.md`](dados/processados/experimento_oficial_2026/e1_completo/resumo.md) · [`resultados.csv`](dados/processados/experimento_oficial_2026/e1_completo/resultados.csv) · [`execucoes.json`](dados/processados/experimento_oficial_2026/e1_completo/execucoes.json)
  - **E2 (SI → CC):** [`resumo.md`](dados/processados/experimento_oficial_2026/e2_completo/resumo.md) · [`resultados.csv`](dados/processados/experimento_oficial_2026/e2_completo/resultados.csv) · [`execucoes.json`](dados/processados/experimento_oficial_2026/e2_completo/execucoes.json)
- Hipóteses provisórias e pendências de dados:
  [`anotacoes/hipoteses_provisorias_2026_10_10.md`](anotacoes/hipoteses_provisorias_2026_10_10.md)
  e [`dados/PENDENCIAS.md`](dados/PENDENCIAS.md)

### Nível 2 — Verificação rápida do ambiente, instância e testes (~2 minutos)

**Pré-requisitos:** Python 3.10+ (validado em Python 3.14.7/3.14.8 com
`optframe==5.1.0`) e o utilitário de sistema `pdftotext` (pacote `poppler` /
`poppler-utils`, usado para extrair os PDFs dos quadros de horários).

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

# 1. Reconstruir dados processados (modo offline, usa fontes versionadas) e instância oficial
python scripts/run_pipeline_2026.py --offline
python scripts/build_official_instance_2026.py

# 2. Rodar a suíte de testes automatizados (166 testes, ~7 s)
python -m unittest discover -s tests

# 3. Rodar uma verificação curta do protocolo oficial (sementes de calibração, 20k avaliações)
python scripts/run_official_experiments_2026.py \
  --sementes calibracao --avaliacoes 20000 \
  --algoritmos sa2,ils,vns --rotulo verificacao_local
```

> **Observação:** instâncias e soluções JSON recriáveis são ignoradas pelo Git e
> geradas localmente pelos comandos acima. O Playwright (`playwright install
> chromium`) só é necessário caso se queira refazer o login interativo do
> scraper no idUFF.

### Nível 3 — Reprodução completa dos lotes oficiais (E3, E1 e E2)

```bash
python scripts/run_official_experiments_2026.py --sementes avaliacao --cenario E3 --rotulo e3_reproducao
python scripts/run_official_experiments_2026.py --sementes avaliacao --cenario E1 --rotulo e1_reproducao
python scripts/run_official_experiments_2026.py --sementes avaliacao --cenario E2 --rotulo e2_reproducao

# Regerar curvas de convergência (CSV/pgfplots) e gráficos SVG do README
python scripts/plot_convergence_2026.py --rotulo e3_completo
python scripts/generate_readme_charts_2026.py
```

Cada cenário completo executa 5 algoritmos × 10 sementes (com paralelismo por
processos; cerca de 45–60 min por cenário em 6 processos). Os algoritmos de
referência em Python são determinísticos por semente; nos métodos nativos do
`pyoptframe 5.1.0`, a semente interna do motor não é configurável e a parada é
por tempo, portanto pequenas variações numéricas são esperadas entre máquinas.

---

## Estrutura do repositório

Para um mapa detalhado de todos os arquivos, tabelas de revisão e diagnósticos,
consulte o [**Índice do projeto (`INDICE.md`)**](INDICE.md).

| Caminho | Conteúdo |
|---|---|
| [`artigo/`](artigo/README.md) | Artigo do TCC em LaTeX (modelo oficial do curso, pronto para Overleaf) |
| [`documento/`](documento/README.md) | Fonte LaTeX da monografia e capítulos |
| [`apresentacao/`](apresentacao/) | Slides de defesa em LaTeX/Beamer |
| [`src/`](src/) | Modelo curricular, avaliador lexicográfico, busca integrada, cenários E1–E3 e adaptador `pyoptframe` |
| [`scripts/`](scripts/) | Pipeline de extração, construção da instância oficial, auditorias, experimentos e gráficos |
| [`tests/`](tests/) | 166 testes automatizados (pipeline, avaliadores, trajetórias H8, cenários e `pyoptframe`) |
| [`dados/brutos/`](dados/brutos/) | Fontes institucionais preservadas como recebidas (PDFs, planilhas e lista de docentes) |
| [`dados/processados/`](dados/processados/) | Tabelas normalizadas, revisões humanas, auditorias e resultados experimentais |
| [`docs/figuras/`](docs/figuras/) | Gráficos SVG gerados dos lotes oficiais para visualização no GitHub |
| [`anotacoes/`](anotacoes/) | Diretrizes de orientação, modelagem matemática, protocolo experimental e hipóteses HP3–HP7 |
| [`webscrap/`](webscrap/) | Coleta pública do Quadro de Horários e preferências históricas |
| [`referencias/`](referencias/) | Bibliografia canônica (`referencias.bib`) e orientações de obtenção |
| [`prototipos/`](prototipos/) | Exemplos de estudo isolados do OptFrame |
| [`modelo_artigo/`](modelo_artigo/) | Pacote original do modelo LaTeX do curso |

Veja também o [plano de execução](PLANO.md), as
[diretrizes do orientador](anotacoes/orientacao.md) e o
[modelo matemático](anotacoes/modelo_matematico.md).

---

## Experimentos exploratórios e diagnósticos auxiliares

Antes da instância oficial de 2026, o desenvolvimento passou por perfis
sintéticos (`sintetica_2026_v1` a `v3`), piloto nativo e checagens paralelas de
viabilidade curricular (H8 por trajetória). Esses artefatos permanecem
versionados para rastreabilidade, separados dos lotes oficiais:

- **Benchmark sintético (`v1`–`v3`):** [`config_sintetica_2026_v1.json`](dados/config_sintetica_2026_v1.json), [`relatorio_experimento_sintetico_2026.md`](dados/processados/relatorio_experimento_sintetico_2026.md) e [`relatorio_experimento_sintetico_2026_v3.md`](dados/processados/relatorio_experimento_sintetico_2026_v3.md).
- **Validação técnica e piloto nativo:** [`anotacoes/validacao_prototipo_2026_09_04.md`](anotacoes/validacao_prototipo_2026_09_04.md) e [`dados/processados/diagnostico_curricular_2026/relatorio.md`](dados/processados/diagnostico_curricular_2026/relatorio.md).
- **Checagem paralela de H8 por trajetória:** [`dados/processados/h8_trajetorias_2026/ampliado/relatorio.md`](dados/processados/h8_trajetorias_2026/ampliado/relatorio.md).

---

## Dados sensíveis e arquivos locais

O scraper pode usar `webscrap/uff_cookies.json` para sessão autenticada no
idUFF; esse arquivo nunca é versionado. Ambientes virtuais, logs, PDFs de
consulta, instâncias/soluções JSON recriáveis e artefatos de ferramentas de IA
permanecem fora do controle de versão (ver [`.gitignore`](.gitignore)).

## Uso de inteligência artificial

Ferramentas de inteligência artificial auxiliam na busca de referências
bibliográficas, na elaboração de scripts de automação e na organização técnica
do repositório. Os dados extraídos foram revisados pelo autor, responsável pela
seleção das referências, pelas decisões metodológicas e pela análise dos
resultados. A condução do trabalho e a autoria acadêmica são exclusivamente do
autor.
