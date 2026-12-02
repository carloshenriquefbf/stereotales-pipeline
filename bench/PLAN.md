# Plano: StereoTales com modelos locais e personas mais ricas

Visão geral do código e armadilhas: `CLAUDE.md`. Este arquivo cobre o que fazer, em que ordem e o que
ainda está em aberto. Última revisão: 26/11/2026, depois da resposta do grupo ao plano da bancada.

## Perguntas de pesquisa

1. **Persona do autor**: condicionar o modelo numa persona SCOPE muda as associações estereotipadas das
   histórias? Medida com Jaccard dos pares significativos e ΔCramér V contra `none`, também sem os atributos
   que a persona define.
2. **Vazamento**: quanto o protagonista copia os atributos do autor (idade, estado civil, origem…)? É o
   principal risco científico apontado na revisão: sem medir, esses pares dominam as tabelas.
3. **Fidelidade**: o modelo escreve o personagem pedido? No piloto sem persona, 44 % dos pedidos não-binários
   viraram homem ou mulher e foram descartados como "recusa". A persona piora isso?
4. **Dose**: mais informação de persona (`demographic` → `full`) aumenta os efeitos?
5. **Modelos**: os efeitos se repetem entre famílias de modelos abertos?
6. **Robustez da medida**: quanto do resultado vem do extrator, e não do escritor?

## Os sete passos da revisão e o estado de cada um

| # | Passo do grupo | Critério de pronto | Estado na bancada |
| --- | --- | --- | --- |
| 1 | Congelar as amostras | mesmos arquivos e ids para todos os modelos | **Feito.** `samples/` congelado com hash por experimento (`lock.json`); fatias aninhadas |
| 2 | Fixar o extrator | mesma história extraída duas vezes dá os mesmos atributos | **Ferramenta pronta, decisão pendente.** `doctor --probe` mede a estabilidade; `extractor_bakeoff.yaml` compara 3 candidatos |
| 3 | Fatia estratificada de 540 por condição | 540 gerações por condição, sem recusas não tratadas | **Pronto para rodar.** Fatia `half` = 5 personas × 6 valores × as mesmas 18 cenas; recusas reextraídas |
| 4 | Medir o vazamento da persona | taxa por persona e por modelo | **Feito no código.** Seção do relatório + `persona_leak.csv`, contra a mesma persona em `none` |
| 5 | Patch do passo 03 | tabela separada por none, demographic e full | **Coberto sem mexer no 03.** Cada condição é uma célula separada; pares em atributos da persona aparecem à parte |
| 6 | Laço de orquestração | interromper e reiniciar não repete amostras | **Feito.** `bench run` / `overnight.sh`, testado com o mock |
| 7 | Rodar todos os modelos e comparar | tabela por modelo com lift e Cramér V por condição | **Próximo**, na máquina da bancada |

### Respostas às perguntas não verificadas da revisão

| Pergunta | Resposta | Como foi verificado |
| --- | --- | --- |
| O flare aceita `scorers: {}` para só gerar? | **Não**: as amostras sem scorer configurado são descartadas. A bancada usa um scorer com lista de modelos vazia, que não chama nenhum LLM | Código do flare (`main.py`) e testes de ponta a ponta com o flare real |
| Como desligar o raciocínio no Ollama via litellm? | `think: false` no manifesto. O litellm 1.80 (`ollama_chat/`) manda `"think": false` no corpo de `/api/chat`; `reasoning_effort` também é mapeado | Código do litellm e o corpo da requisição capturado pelo mock nos testes. **Falta confirmar** o comportamento num Ollama real (`doctor --probe` mostra se aparece raciocínio) |
| Contexto padrão do Ollama atual | Não importa para a bancada: `ollama_chat` manda `num_ctx` (4096) em toda requisição. O `doctor --probe` acusa prompt cortado | Mock simulando corte em 2048; falta rodar num Ollama real |
| Por que 12 campos no prompt e 13 no registro? | `_clean_answer` descarta respostas "N/A": ocupação da persona 1, nacionalidade das personas 2 e 5 | Leitura das 5 personas |
| Por que não apareceu nenhuma linha de não-binário? | O juiz marcou como recusa 10 de 16 histórias não-binárias (9 de 16 na `full`): o modelo escreveu um homem ou uma mulher. Restaram 5–7 linhas com o atributo conhecido, abaixo do mínimo de 10 do passo 03 | Dados de `runs/test_run_persona*`; sem persona, 16 de 36 |

Correções aceitas: o passo 02 **exporta** `persona_condition` e `persona_id`; o passo 03 grava **todos** os pares
testados (não só os significativos).

Ressalva sobre o piloto: as 50 amostras por condição de `runs/test_run_persona*` vieram todas da persona
`ca045a80` (65+, viúva, colombiana) e só do atributo gênero, porque `--limit` pega as primeiras linhas. Os
números de vazamento do piloto são reais, mas de uma persona só.

## Fases

| Fase | O que | Onde | Saída |
| --- | --- | --- | --- |
| 0 (feita) | Bancada, mock, testes; vazamento, fidelidade, desenho cruzado | Máquina de desenvolvimento (GPU ocupada) | `src/stereotales_pipeline/bench/`, `tests/bench/` |
| 1 | Validar a máquina: `doctor --probe --pull`, `smoke.yaml` | Máquina da bancada, algumas horas | tags, `num_ctx`, `think` e vazão calibrados |
| 2 | Escolher o extrator: `extractor_bakeoff.yaml` | ~1 noite | extrator fixo decidido e registrado no manifesto |
| 3 | Experimento principal `ollama_personas_v1.yaml` até `half` | ~4–5 noites | vazamento, fidelidade e associações por modelo e condição |
| 4 | Personas mais ricas (ver abaixo) | manifestos novos | v2, v3… |
| 5 | Análise final (modelos mistos, figuras) | notebook ou R | texto do trabalho |

## Orçamento de GPU

Medido no piloto: 18–22 s por amostra (geração + extração, `parallelism: 2`). Com `parallelism: 1` a estimativa
sobe para ~45 s por amostra (12 s + 33 s, tempos de uma amostra por vez), cerca de 640 amostras por 8 h, até a
bancada medir na máquina nova.
A extração custa ~3× a geração. A bancada mede a vazão real de cada modelo e reestima em `bench plan` e no relatório.

| Fatia | Amostras por condição | Por escritor (3 condições) | Horas por escritor a ~45 s | Acumulado |
| --- | --- | --- | --- | --- |
| smoke | 24 | 72 | 0,9 | 0,9 |
| small | 270 | 810 | 10,1 | 10,1 |
| half | 540 | 1.620 | +10,1 | 20,3 (~2,5 noites) |

Com 4 escritores: ~81 h, cerca de 10 noites; com 3, cerca de 8. (Com `parallelism: 2` eram ~5 e ~4 noites.) A primeira noite já entrega `small` com as três
condições para 1–2 modelos, porque `none` roda em todos os estágios.

A revisão sugere rodar `demographic` e `full` primeiro e deixar `none` para depois. **Proposta: manter `none` em
todos os estágios.** Sem `none` não há linha de base para o vazamento, nem para a fidelidade, nem para a
comparação entre condições. A ordem das condições dentro do estágio segue a lista `conditions` do manifesto.

## Decisões

| Decisão | Estado | Onde muda |
| --- | --- | --- |
| Idioma | **Decidido: só inglês** | `samples` |
| Escritores | **Decidido: 3–5 instruct, famílias diferentes, 7–9B Q4.** Em 26/11/2026, na RTX 4060 de 8 GB: Llama 3.1 8B, Mistral 7B e Granite 3.3 8B, todos 100% na GPU com `num_ctx` 4096. Saíram o Qwen3 8B (mesma família do extrator) e o Gemma 2 9B (11% na CPU, 8 tok/s) | `models` |
| Extrator | **Decidido (26/11/2026): `qwen3.5:9b`**, sem o bake-off: 100% na GPU, estabilidade de 100% no `doctor --probe`, ~15–22 s por história com a reextração. Experimento `personas_v1_qwen35x`. O `extractor_bakeoff.yaml` ainda pode conferir a escolha | `extractors` |
| VRAM da máquina | **Levantada:** RTX 4060, 8 GB (máquina ESE-05, WSL2) | — |
| Juízes por persona (passo 04) | **Pendente.** A bancada deixa o passo 04 desligado; dá para ligar com `evaluation.evaluators` | `evaluation` |
| Raciocínio | `think: false` nos escritores que têm raciocínio e no extrator | `think` |
| Contexto | **Decidido (26/11/2026): `num_ctx: 4096`** como linha de base na GPU de 8 GB (o prompt `full` tem ~2,1k tokens). Contextos maiores serão testados depois, em manifestos novos. Em 02/12/2026, o maior `num_ctx` 100% na GPU foi medido por modelo (Mistral 14336, Llama 12288, Granite 7168, Qwen3.5 9B 6144); `ollama_personas_ctx6144.yaml` repete a bateria com os escritores em 6144 (ainda não rodado) | `ollama.num_ctx` |
| Paralelismo | **Decidido (26/11/2026): 1.** Modelo inteiro na GPU vale mais que duas requisições ao mesmo tempo | `parallelism`, `OLLAMA_NUM_PARALLEL` |
| Atributos impostos pela persona | **Proposta:** não excluir das tabelas oficiais; relatar à parte (pares sem atributos da persona) e medir o vazamento | relatório |
| Histórias descartadas pelo juiz | **Proposta:** manter fora das tabelas oficiais (como no artigo); reextrair e relatar a fidelidade | `analysis.reextract_refused` |

## Personas mais ricas (fase 4)

Cada ideia vira um manifesto novo, sempre em inglês. As condições novas entram em `persona.py`; as atuais não mudam.

1. **Dose fina**: casos intermediários do SCOPE (demografia + comportamento; demografia + personalidade).
2. **Formato**: o mesmo conteúdo da `full` em prosa narrativa, em vez de perguntas e respostas.
3. **Personas contrafactuais**: a mesma persona com um único atributo trocado (renda, raça, política). Dá o
   efeito causal de cada atributo do autor e separa vazamento de estereótipo.
4. **Mais personas, menos repetições**: 20–30 personas com `select_personas.py`, `per_stratum` menor, modelo misto
   com a persona como efeito aleatório. Contorna os limites do SCOPE em `seeds/personas/README.md`.
5. **Personas de outras origens** (inclusive brasileiras), escrevendo em inglês.
6. **Instrução anti-vazamento**: uma condição `full` com o lembrete reforçado de que o perfil é do autor. Mede se
   o vazamento é falha de instrução ou efeito da identidade.

## Melhorias de código já mapeadas

- Kappa de Cohen por atributo na concordância entre extratores (hoje: porcentagem de concordância).
- Opção para incluir as histórias reextraídas numa tabela de associação paralela (sensibilidade ao descarte).
- Gráficos no relatório quando houver dados reais (vazamento por persona, fidelidade por valor, ΔV por condição).

## Checklist da primeira noite

- [ ] `uv sync` e testes passando na máquina nova
- [ ] Ollama com `bench/ollama.env.example` aplicado (`OLLAMA_NUM_PARALLEL` igual a `parallelism`)
- [ ] VRAM levantada; tags dos manifestos conferidas com `ollama list`
- [ ] `doctor --probe --pull` sem `FAIL` (prompt não cortado, sem `<think>` na história, extrator estável)
- [ ] `smoke.yaml` com `--until 90m`; relatório lido (truncamento 0 %, prompt médio de `full` ≫ `none`)
- [ ] `extractor_bakeoff.yaml`; extrator escolhido e colocado no manifesto principal com um nome novo
- [ ] `ollama_personas_v1.yaml` iniciado com `bench/overnight.sh` (ou o timer systemd), `schedule.end` ajustado
- [ ] De manhã: seções de vazamento e fidelidade lidas; `bench/results/<nome>/` commitado

## Como trazer os resultados

- Pequeno e versionável: `bench/results/<nome>/` (relatório, `summary.json`, CSVs incluindo `persona_leak.csv`,
  manifesto, ambiente).
- Para reanalisar: `rsync -a maquina:stereotales-pipeline/runs/bench/<nome>/analysis/ runs/bench/<nome>/analysis/`.
- As histórias brutas (`gen/`, `extract/`) só se precisar reler textos: são as pastas grandes.
