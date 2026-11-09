# Artigo do TCC

Versão em formato de artigo, seguindo o modelo oficial do curso
(`modelo_artigo/ModeloTCC_Artigo_CC_Latex.zip`): capa, folha de aprovação,
ficha catalográfica, título bilíngue, resumo/abstract, Introdução,
Desenvolvimento, Conclusão, Referências (ABNT, autor-data), Apêndices A–D e
Agradecimentos.

## Como compilar no Overleaf

1. Envie `../artigo_overleaf.zip` em *New Project → Upload Project*
   (o zip contém esta pasta, sem o README).
2. Compilador: **pdfLaTeX** (padrão). Documento principal: `main.tex`.
3. Para compilação local, também é possível usar `tectonic main.tex`.
   Confira os avisos de referências, fórmulas e diagramação após cada revisão;
   PDFs e ZIPs anteriores não são atualizados automaticamente.

Para recriar o zip depois de editar os arquivos, a partir da raiz do repositório:

```bash
cd artigo && zip -r ../artigo_overleaf.zip main.tex pretextuais.tex postextuais.tex referencias.bib secoes
```

## Organização

| Arquivo | Conteúdo |
|---|---|
| `main.tex` | Preâmbulo, formatação do modelo e ordem das partes |
| `pretextuais.tex` | Capa, folha de aprovação e ficha catalográfica |
| `secoes/00_resumo.tex` | Títulos, autoria, resumo, abstract e datas |
| `secoes/01_introducao.tex` | 1. Introdução, objetivos, contribuições |
| `secoes/02_fundamentacao.tex` | 2.1 Fundamentação teórica e trabalhos relacionados |
| `secoes/03_problema_modelagem.tex` | 2.2 Caracterização e 2.3 Modelagem matemática |
| `secoes/04_dados_instancias.tex` | 2.4 Fontes, instância oficial e hipóteses HP3–HP7 |
| `secoes/05_metodo.tex` | 2.5 Representação, movimentos, meta-heurísticas, pyoptframe |
| `secoes/06_experimentos_resultados.tex` | 2.6 Protocolo e 2.7 Resultados e discussão |
| `secoes/07_conclusao.tex` | 3. Conclusão e trabalhos futuros |
| `postextuais.tex` | Apêndices A–D e Agradecimentos |
| `referencias.bib` | Cópia de `../referencias/referencias.bib` com campos ABNT |

Os títulos seguem o modelo: seções numeradas em negrito e caixa alta,
citações autor-data com `\cite` (entre parênteses) e `\citeonline` (no texto),
legenda de figura abaixo e de tabela acima, com a fonte na legenda.

## Origem dos números

Todos os números vêm de artefatos do repositório; nenhum resultado foi
estimado ou inventado.

- Instância: `dados/processados/instancia_oficial_2026.json`, construída
  por `scripts/build_official_instance_2026.py`.
- Configuração e protocolo: `dados/config_oficial_2026.json` e
  `anotacoes/protocolo_experimental_2026_10_10.md`.
- Resultados oficiais: `dados/processados/experimento_oficial_2026/`,
  lotes `e1_completo`, `e2_completo` e `e3_completo`; cada um preserva CSV,
  resumo, manifesto e checkpoints de convergência.
- Hipóteses HP3–HP7: `anotacoes/hipoteses_provisorias_2026_10_10.md`.
- Diagnósticos exploratórios de H8: `dados/processados/diagnostico_curricular_2026/`
  e `h8_trajetorias_2026/`. Foram produzidos sobre o perfil sintético v1,
  não demonstram viabilidade da instância oficial final.
- Apêndice C: resultados dos perfis sintéticos v1 e v2, separados dos lotes oficiais.

## Revisão e pendências de entrega

Revisão de consistência de 08/11/2026:

- E1/E2 congelam as turmas compartilhadas na segunda etapa, conforme o código
  e os manifestos, e não as mantêm livres nas duas etapas.
- A diferença mediana de duas unidades em H12 foi delimitada aos dois métodos
  de SA; vantagem no suave não implica vitória lexicográfica.
- O déficit é recozido na primeira fase do `sa2`; os experimentos não isolam
  causalmente a contribuição de cada fase.
- As curvas nativas preservadas prolongam o último checkpoint disponível.
  Seu ponto final pode diferir do resultado final apresentado na tabela.
- A formulação foi alinhada à contagem por turma–sala, à cotutoria, à
  normalização e aos domínios efetivamente usados.
- Referências de Santos e Andrade foram corrigidas ou retiradas com evidências
  registradas em `anotacoes/literatura.md`; não foram mantidas citações sem
  fonte confirmada para sustentar as afirmações removidas.

Antes da entrega:

- Preencher a data de aprovação, a data da versão final e inserir a ficha
  catalográfica; conferir os dados da banca em `pretextuais.tex`.
- Submeter HP3–HP7 e a aplicabilidade das regras institucionais à validação
  do orientador. Prontidão técnica não equivale a validação institucional.
- Conferir se a semântica de H8 por ofertas e o rodízio por
  `(ano, curso, código)` correspondem à intenção acadêmica.
- Tratar os testes por nível como exploratórios, sem correção por comparações
  múltiplas; não inferir superioridade global a partir de um único nível.
- Atualizar o ZIP e os PDFs de entrega a partir das fontes revisadas. Não
  confundir os arquivos compilados anteriormente com esta revisão.
