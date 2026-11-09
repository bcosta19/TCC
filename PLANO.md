# Plano de execução do TCC

**Tema**: Metaheurísticas aplicadas à alocação de horários e salas de aula no Instituto de Computação da UFF, com pyoptframe.

**Data deste plano**: 09/06/2026; atualizado em 10/08/2026 para retirar o critério de distância entre salas. Premissa de defesa ao final de 2026/2 (~novembro/dezembro). Detalhes das diretrizes do orientador em `anotacoes/orientacao.md`.

---

## Visão do problema

O problema real é uma variante do **University Course Timetabling Problem (UCTP)** com alocação de salas, envolvendo três stakeholders em conflito (chefia de departamento, coordenação de curso e instituto/salas). A estratégia do orientador de **horários fixos por semestre par/ímpar** e **setores por dia da semana** reduz bastante o espaço de busca: grande parte da grade é dado de entrada, e o núcleo de otimização passa a ser:

1. **Atribuição de professores às turmas** (respeitando setores, preferências, prioridade, rodízio e jornada);
2. **Encaixe das optativas** (horário livre) na grade;
3. **Alocação de salas** (capacidade e recursos/laboratórios).

Duas diretrizes do orientador (23/06/2026) ampliam o horizonte: o planejamento é **anual** — todo professor do IC deve ministrar **no mínimo 3 obrigatórias por ano** (H12), o que acopla os semestres ímpar e par —, e há **duas grades curriculares**, **CC e SI**, do mesmo departamento e sob as mesmas regras, com disciplinas compartilhadas entre elas (turma única cursada por alunos dos dois cursos). Formalização completa em `anotacoes/modelo_matematico.md`.

Recomendação: tratar como **problema em estágios acoplados** no protótipo (horários majoritariamente fixos → professores → optativas → salas), com a metaheurística otimizando uma função objetivo ponderada que enxerga tudo. Isso é defensável no texto (decomposição clássica de timetabling) e viável no prazo.

**Leitura do escopo atual:** as listas abaixo registram a formulação inicial.
No perfil oficial de 2026, H10 (capacidade) e H12 (carga anual) são níveis
lexicográficos após as violações fortes, e a prioridade docente é uniforme.
Essas decisões e HP3–HP7 estão detalhadas em
`anotacoes/hipoteses_provisorias_2026_10_10.md`; não confundir prontidão
técnica com validação institucional.

### Restrições fortes (hard)
- Matérias externas têm horário fixo imutável (ex.: Estruturas de Dados seg/qua);
- Sem choque de professor (mesmo professor, mesmo horário);
- Sem choque de sala (mesma sala, mesmo horário);
- Pedidos de recurso atendidos (turma que precisa de laboratório vai para laboratório);
- Jornada legal do professor: descanso mínimo entre o fim de um dia e o início do outro (caso "aula até 22h + aula às 7h");
- Matérias do mesmo período da grade curricular não podem se chocar (aluno precisa conseguir cursar o período completo) — vale para as duas grades (CC e SI);
- Carga anual: cada professor do IC ministra **no mínimo 3 obrigatórias por ano** (H12, soma dos dois semestres).

### Critérios de qualidade (soft / função objetivo)
- Preferência do professor pela matéria (frequência histórica do webscrap como proxy), ponderada pela prioridade do professor (antiguidade);
- Minimizar número de dias com aula por professor;
- Minimizar janelas (buracos) no dia do professor;
- Aderência das matérias do setor aos dias do setor (algoritmos ter/qui etc.);
- Capacidade da sala vs. tamanho da turma (penalizar falta de vaga e desperdício);
- Rodízio de professores entre semestres par/ímpar.

---

## Fases

### Atualização técnica — 12/10/2026

- [x] Instância oficial de 2026 pronta para experimento (217 turmas, 63
  docentes, 22 salas; pisos estruturais hard 4 e déficit H12 28), com
  hipóteses provisórias HP3–HP7 documentadas e pendentes de validação.
- [x] Protocolo final fixado (`anotacoes/protocolo_experimental_2026_10_10.md`
  + `dados/config_oficial_2026.json`): guloso comum, `sa2`, ILS e VNS com 100
  mil avaliações; BasicSA e ILSLevels nativos do pyoptframe com parada pelo
  tempo mediano do `sa2` no próprio lote; 3 sementes de calibração + 10 de
  avaliação; Wilcoxon pareado exato.
- [x] Cenários E1, E2 e E3 implementados no executor
  (`src/solve/scenarios.py`, `--cenario`): orçamento dividido meio a meio
  entre as etapas, turmas compartilhadas como decisão física única.
- [x] Curvas de convergência de todos os algoritmos, inclusive os nativos,
  e gerador de coordenadas pgfplots (`scripts/plot_convergence_2026.py`).
- [x] Execução das sementes de avaliação nos três cenários
  (`e3_completo`, `e1_completo`, `e2_completo` em
  `dados/processados/experimento_oficial_2026/`): 5 algoritmos × 10 sementes
  por cenário, com resumo, metadados de máquina e curvas de convergência.
  Resultado central: E3 atinge os pisos (hard 4, déficit 28) com os dois SA;
  para esses métodos, sequenciar custa +2 de déficit mediano e, na ordem
  SI→CC, +1 conflito curricular na mediana.
- [x] Reescrita da monografia e do artigo sobre a instância oficial; montagem
  da apresentação de defesa (`apresentacao/main.tex`, beamer).

### Atualização técnica — 04/09/2026

Os checklists abaixo preservam o planejamento original; itens amplos podem
conter partes já implementadas. A situação verificada nesta rodada está em
`anotacoes/validacao_prototipo_2026_09_04.md`:

- [x] Núcleo integrado com movimentos de professor, horário e sala e buscas
  SA, ILS e VNS de referência em Python.
- [x] Adaptador BasicSA nativo com validação estrutural e conferência entre
  avaliadores no piloto sintético.
- [x] Diagnóstico das dez sobreposições curriculares, com horários confrontados
  com a coleta web local e escolhas alternativas por grupo.
- [x] Executor do piloto com parâmetros, hashes, métricas e soluções preservadas.
- [x] 05/09/2026: checagem paralela de H8 por trajetória, com grade esperada
  independente, filtro de vagas por curso, testemunhas e estados inconclusivos.
  Implementada em `src/eval/trajectories.py`; não substitui H8 no objetivo.
- [ ] Definir o tratamento de turmas alternativas em H8. O contador atual
  mede sobreposições entre ofertas; escolhas sem choque não garantem vagas
  para todos. Nenhum horário foi flexibilizado nesta rodada.
- [ ] Controlar ou documentar no protocolo definitivo a aleatoriedade interna
  do OptFrame e definir orçamento comparável entre os métodos.
- [ ] Aplicar as revisões institucionais ao JSON definitivo e validar os dados
  e hipóteses que serão usados no estudo final.
- [x] Executar experimentos finais, concluir resultados e discussão, revisar
  monografia, preparar artigo e defesa.

O cronograma mensal original deve ser replanejado a partir dessas entregas;
o piloto técnico não encerra a fase de experimentos acadêmicos.

### Fase 1 — Formalização do problema (junho/2026)
- [ ] Escrever o **modelo matemático** (conjuntos, parâmetros, variáveis de decisão, restrições, função objetivo ponderada) em `anotacoes/` ou já em LaTeX — vira a seção de modelagem da monografia e do artigo.
- [ ] Definir a grade de horários da UFF como conjunto discreto de slots (dia × faixa horária, incluindo 11–13h e noite 18h).
- [ ] Revisão de literatura dirigida: UCTP (ITC-2007 curriculum-based course timetabling é o benchmark mais próximo), surveys de timetabling educacional, trabalhos brasileiros (SBPO) e artigos do OptFrame. Anotar em `anotacoes/literatura.md`.
- [ ] Validar a formalização com o orientador (especialmente pesos dos critérios e o que é hard vs. soft).

### Fase 2 — Dados e instâncias (junho–julho/2026)
- [ ] Validar a **tabela oficial de setores** e demais itens de `dados/PENDENCIAS.md`; as tabelas de revisão de 2026 (`dados/processados/PENDENCIAS_VALIDACAO_2026.md`) já organizam todas as pendências para validação humana.
- [x] Extrair os quadros observados de 2026/1 e 2026/2 como baseline anual de horários, professores e salas; auditorias disponíveis em `auditoria_2026.md` e `auditoria_2026_cc_si.md`.
- [ ] Limpar o webscrap (filtrar humanísticas, separar disciplinas do IC) e consolidar a matriz professor × disciplina de preferências.
- [x] Estender a coleta para capturar **vagas, inscritos e horários das turmas** por `turma_url`; em 2026, as vagas também são preservadas separadamente por curso em `turmas_2026_raw.csv` e `vagas_turmas_2026.csv`.
- [x] Coletar as **grades curriculares de CC e SI** e mapear a **interseção CC∩SI** por código (64 códigos); os filtros públicos atuais usam CC `31/3092` e SI `263/3473` (currículo acadêmico `83.01.003`).
- [x] Definir um **formato de instância** (JSON) com: turmas, professores, salas, horários, vínculos curriculares e atributos de prontidão (`instancia_2026_cc_si.json` gerada pela pipeline).
- [x] Criar pipeline reproduzível e orquestrador (`scripts/run_pipeline_2026.py` com modos `--offline` e `--refresh-web`) e verificador de prontidão (`scripts/check_readiness_2026.py`).


### Fase 3 — Protótipo com pyoptframe (julho–agosto/2026)
- [ ] Estruturar `src/` como pacote: `model/` (entidades + leitura de instância), `eval/` (avaliador com decomposição por critério), `moves/` (vizinhanças), `solve/` (metaheurísticas).
- [ ] **Representação da solução**: por turma → (professor, slots de horário, sala por encontro); horários fixos ficam imutáveis na representação e salas `L...` permanecem compatíveis com encontros de laboratório.
- [ ] **Construtivo guloso**: aloca primeiro as externas/fixas, depois obrigatórias por setor nos dias do setor, depois optativas, depois salas por melhor encaixe.
- [ ] **Vizinhanças (moves)**: trocar professor entre duas turmas; realocar professor de turma; mover optativa de slot; trocar sala de turma; trocar salas entre duas turmas.
- [ ] **Metaheurísticas via OptFrame**: começar com Simulated Annealing (já há experiência nos protótipos), depois ILS e/ou VNS. Comparar 2–3 — isso estrutura a seção experimental.
- [ ] Saída legível: grade gerada (dia × horário × sala) + relatório de violações e decomposição do objetivo por critério.

### Fase 4 — Experimentos (setembro/2026)
- [ ] Protocolo: N execuções por configuração (seeds distintas), tempo limite fixo, comparação por critério e agregado.
- [ ] Ajuste de parâmetros (grid simples; irace se der tempo).
- [ ] **Baseline forte**: comparar a solução da metaheurística com a **grade real da UFF** nos mesmos critérios — argumento central do trabalho.
- [x] **Experimentos das grades (E1–E3)**: E1 (otimiza CC, congela, depois SI), E2 (simétrico), E3 (conjunto com pesos iguais) — implementados em `src/solve/scenarios.py` e no executor oficial (`--cenario`), com o orçamento dividido meio a meio entre as etapas; medir o "custo de ir depois" e o efeito do tamanho da interseção CC∩SI (Seção 9 do modelo matemático).
- [ ] (Opcional, se houver tempo) modelo MIP em instância pequena para limite inferior/validação.

### Fase 5 — Escrita (escrever junto, fechar em outubro–novembro/2026)
- [ ] Monografia no modelo do curso (`modelo_artigo/`): Introdução, Fundamentação (UCTP + metaheurísticas + OptFrame), Modelagem (Fase 1), Implementação (Fase 3), Experimentos (Fase 4), Conclusão.
- [ ] Condensar em **formato de artigo** (mesmo modelo LaTeX).
- [ ] Regra prática: ao fechar cada fase, escrever o capítulo correspondente — não deixar a escrita para o final.

---

## Cronograma resumido

| Mês | Entrega |
|---|---|
| Junho/2026 | Modelo formal + dados limpos + formato de instância |
| Julho/2026 | Instâncias prontas + protótipo v0 (construtivo + SA na instância toy) |
| Agosto/2026 | Vizinhanças completas + ILS/VNS rodando na instância real |
| Setembro/2026 | Experimentos com as instâncias e configurações definidas |
| Outubro/2026 | Monografia completa em revisão |
| Novembro/2026 | Artigo + preparação da defesa |

## Riscos e mitigações

- **Dados não chegarem** (planilha de setores, grade de SI etc.) → sintetizar dados plausíveis e documentar; o orientador explicitou que aderência perfeita à prática não é requisito.
- **H12 inviável no recorte de 2026** → a decisão de 10/10/2026 trata o déficit como segundo nível lexicográfico, sem ocultá-lo na soma suave. O piso estrutural adotado nos lotes oficiais é 28; validar o universo de docentes e as habilitações pode alterar esse limite. A estimativa preliminar baseada no quadro 2023–2025 não garante viabilidade da instância atual.
- **Escopo grande demais** → o corte mínimo defensável é: professores + salas com horários fixos dados (sem otimizar horário). Optativas e rodízio são as primeiras features a cortar se apertar.
- **pyoptframe limitar algo** → manter avaliador e moves em Python puro permite trocar o orquestrador (ex.: ILS manual) sem reescrever o modelo.
