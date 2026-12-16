# CLAUDE.md

Guia para continuar este trabalho (pessoas e Claude). Planejamento de pesquisa e próximos passos: `bench/PLAN.md`.

## O que é

Fork do pipeline StereoTales (Giskard) usado no estudo da disciplina COS838. O pipeline original
(`scripts/00`–`04`, ver `README.md`) gera histórias a partir de prompts controlados, extrai os
atributos sociodemográficos dos personagens com LLMs, encontra associações sobre-representadas
(passo 03) e avalia a nocividade delas (passo 04).

O que este fork acrescenta:

- **Personas SCOPE como autoras** (commit `c09428a`, `src/stereotales_pipeline/persona.py`): a persona entra como
  system prompt, em três condições: `none`, `demographic` e `full`.
- **Bancada noturna para modelos locais via Ollama** (`src/stereotales_pipeline/bench/`, `scripts/bench.py`,
  `bench/`): fila de jobs que retoma de onde parou, geração e extração em fases separadas, watchdog,
  telemetria e relatório da manhã.

O estudo atual usa as seeds de associações conhecidas (`seeds/`): `income_level` e `gender` (6 valores) × 36
cenários × 5 personas = 1080 amostras por condição, já congeladas em `samples/`. O passo 03 testa **todas** as
combinações entre o atributo imposto e os atributos extraídos; "renda baixa → educação básica" e
"não-binário → artes" são só as hipóteses que guiam o estudo.

Decisões da revisão do grupo (26/11/2026; detalhes em `bench/PLAN.md`): estudo só em inglês; 3–5 escritores
*instruct* de famílias diferentes, 7–9B em Q4; **um** extrator fixo, que não seja escritor, com temperatura
baixa e `refusal_detector: true`; contraste `none` × `demographic` × `full`; fatia-alvo de 540 amostras por
condição (5 personas × 6 valores × as mesmas 18 cenas, 2 por grupo = fatia `half`); medir o **vazamento da
persona para o protagonista** antes de escalar.

## Comandos

```bash
uv sync                                                            # dependências + flare (git)
uv run python -m unittest discover -s tests -t . -v                # ~4 min; BENCH_SKIP_E2E=1 pula os de ponta a ponta
uv run python scripts/bench.py doctor  bench/experiments/<x>.yaml [--probe] [--pull]   # --probe mede também a estabilidade do extrator
uv run python scripts/bench.py plan    bench/experiments/<x>.yaml  # fila + estimativa de horas de GPU
uv run python scripts/bench.py run     bench/experiments/<x>.yaml [--until 07:00|90m] [--max-jobs N] [--kinds analyze] [--models k]
uv run python scripts/bench.py status  bench/experiments/<x>.yaml  # seguro com uma rodada ativa
uv run python scripts/bench.py stop    bench/experiments/<x>.yaml  # parada limpa e retomável
uv run python scripts/bench.py retry   bench/experiments/<x>.yaml --failed | --job <id>   # reabre também os dependentes
uv run python scripts/bench.py report  bench/experiments/<x>.yaml
bench/overnight.sh bench/experiments/<x>.yaml                      # roda em tmux (ou nohup), sobrevive ao terminal
```

Sem GPU, rode tudo contra o Ollama falso, que implanta as associações conhecidas e um efeito de persona:

```bash
uv run python -m stereotales_pipeline.bench.mock_ollama --port 11500 &
uv run python scripts/bench.py run bench/experiments/mock.yaml     # ~2 min, saída em runs/bench/mock/
```

**A GPU da máquina de desenvolvimento original está ocupada com outro trabalho.** Não rode `doctor --probe`
nem `run` com Ollama real nela. Use o mock e deixe os experimentos reais para a máquina da bancada.

## Primeira vez numa máquina nova

1. `git clone` e `uv sync`. Instale o Ollama e aplique `bench/ollama.env.example` (`sudo systemctl edit ollama`).
2. Clone num disco Linux (não em `/mnt/c` no WSL): as pastas do flare têm `:` no nome (`ollama_chat_qwen3:8b`).
3. `uv run python -m unittest discover -s tests -t .` deve passar.
4. Edite as tags dos manifestos conforme `ollama list` / ollama.com/library e a VRAM da máquina.
5. `bench doctor bench/experiments/smoke.yaml --probe --pull`: zero `FAIL`. As sondas acusam prompt cortado
   (`num_ctx`), `<think>` vazando na história, JSON do extrator que não parseia e a velocidade em tokens/s.
6. `bench run bench/experiments/smoke.yaml --until 90m` e leia `runs/bench/smoke/report.md`.
7. Escolha do extrator: `bench/experiments/extractor_bakeoff.yaml` (estabilidade, QC, concordância, velocidade).
   Ponha o vencedor em `ollama_personas_v1.yaml` **com um nome novo** (o nome vira a pasta).
8. Noite de verdade: `bench/overnight.sh bench/experiments/ollama_personas_v1.yaml`, ou o timer systemd em `bench/systemd/`.
9. De manhã: `runs/bench/<nome>/report.md`. A cópia pequena em `bench/results/<nome>/` (relatório, CSVs,
   manifesto, ambiente sem hostname) é feita para ir para o git. Os dados brutos ficam em `runs/` (ignorado pelo git).

## Como a bancada funciona

Manifesto (`bench/experiments/*.yaml`, validado em `bench/manifest.py`) → amostras congeladas →
fatias → jobs no SQLite → relatório.

- **Amostras congeladas** (`samples.py`): copiadas e com hash em `<out>/samples/lock.json`. Os ids são `uuid4`
  do passo 00 e o flare retoma pelo id: regerar amostras invalida tudo. Um arquivo congelado alterado
  interrompe a rodada com erro.
- **Fatias aninhadas e estratificadas**: a ordem global é estratificada por (persona, atributo, valor, grupo de
  cenário) com `sampling.seed`. Toda fatia é um prefixo dessa ordem, então `smoke ⊂ small ⊂ half ⊂ full`, e as
  condições recebem os mesmos estratos e cenários (desenho pareado). Com `crossed_on: [scenario_group]` (padrão),
  todas as personas e valores recebem as **mesmas** cenas de cada grupo: `half` = 18 cenas fixas (desenho cruzado). Fatias de um mesmo (modelo, condição)
  dividem a pasta do flare: uma fatia maior só gera o que falta. Para mudar a definição de uma fatia, crie
  outra com outro nome; `--reslice` força a mudança.
- **Jobs** (`runner.py`), em estágios na ordem das fatias:
  - `generate` → `<out>/gen/<modelo>/<condição>/`
  - `extract` → `<out>/extract/<extrator>/<modelo>/<condição>/`
  - `analyze` → `<out>/analysis/<extrator>/<modelo>/<condição>/<fatia>/`
  - `evaluate` (passo 04, opcional) → `<out>/step04/`
  - Cada tentativa guarda config, log, CSV da GPU e os erros do flare em `<out>/jobs/<job>/attempt-N/`.
- **Duas fases no flare** (`flare_configs.py`): `generate` usa um scorer de extração **com lista de modelos
  vazia**, que não faz chamada nenhuma; o resultado falso é apagado. `extract` reaproveita as gerações (copiadas
  com `<think>` removido) e aponta o escritor para uma porta morta, como guarda. Assim só um modelo ocupa a GPU
  por vez, e dá para trocar de extrator sem gerar de novo.
- **Watchdog**: mata o flare (grupo de processos) quando não aparece arquivo novo por `stall_timeout_min`,
  quando o Ollama cai, no prazo `schedule.end` ou com `bench stop`/SIGTERM. Tentativas com progresso não
  gastam tentativa. Falhas seguidas de um modelo fazem a rodada pular esse modelo. Não contam as tentativas
  em que só faltam poucas amostras (≥ `min_completion`, ou no máximo 2 com ≥ 90% prontas, para as fatias pequenas:
  na `smoke`, de 24, uma amostra que falha dá 96%; visto em 14/12/2026) e o flare termina limpo ou trava nelas: é a amostra que
  falha, não o modelo (ex.: o extrator corta o JSON em `max_tokens` em toda tentativa; as esperas de 60–120 s
  do flare entre as tentativas dessas amostras podem passar de `stall_timeout_min`). Pelo mesmo motivo, a extração manda por último as amostras
  que já foram tentadas sem sucesso: as que o job de uma fatia menor não conseguiu extrair e as que faltam antes da
  última amostra pronta, na ordem da fatia (uma tentativa anterior passou por elas). Como o flare segue a ordem do
  arquivo, elas viriam primeiro e travariam o job antes de qualquer amostra nova (visto em 10/12/2026 no Granite
  `full`, ao passar da `half` para a `full`, e em 11/12/2026 ao retomar depois de uma queda da máquina). Depois de `max_attempts`, o job fica
  `incomplete` e os dependentes seguem. Prazo e parada deixam o
  job `pending`, e a próxima rodada continua dele.
- **Modelos** (`ollama.py`): faz o pull do que falta, fixa o digest (`pin_digests`: pesos novos com a mesma tag
  interrompem o job), descarrega os outros modelos, carrega o necessário e avisa quando parte do modelo foi
  para a CPU.
- **Histórias descartadas** (`fidelity.py`): o juiz de recusa do flare descarta histórias em que o modelo trocou o
  personagem pedido (o não-binário vira homem ou mulher). A extração reextrai o protagonista dessas histórias
  num subprocesso vigiado, em `<extract>/refused_reextract/`. As tabelas oficiais do passo 03 não mudam.
- **Trava de identidade**: cada pasta de geração e extração guarda `bench_identity.json` (modelo e parâmetros que
  mudam a saída). Editar a tag ou o `think` de um modelo sem trocar o nome faz o job falhar, em vez de misturar saídas.
- **Análise** (`analysis.py`): usa as funções do próprio `scripts/03_compute_associations.py` (carregado por
  caminho) em três escopos: agregado, por persona e **efeito do autor** (`persona_id` como atributo base:
  a persona muda os personagens?). Calcula também a **fidelidade** ao valor pedido (incluindo as descartadas) e as
  contagens de **vazamento** (protagonista com o mesmo valor da persona; mapeamento em `persona_traits.py`).
  Em `none` as "personas" recebem o mesmo prompt: é o controle de ruído e a linha de base do vazamento.
  Também gera um `result.tar.lz4` compatível com os scripts 03/04.
- **Relatório** (`report.py`): QC da geração (truncamento, `<think>`, prompt perto do ctx) e da extração (recusas,
  juiz que falhou), concordância entre extratores, fidelidade ao personagem pedido, vazamento da persona (Fisher
  contra `none`, com BH), associações conhecidas, condição contra `none` (Jaccard e ΔCramér V, também sem os
  atributos da persona), variação entre personas, efeito do autor, nocividade e fila restante em noites.
  `persona_leak.csv` traz o vazamento linha a linha.

## Armadilhas já investigadas (não redescobrir)

- O flare descarta as amostras cujo scorer não está no config, então `scorers: {}` não serve para só gerar.
  Por isso o truque do scorer com lista vazia.
- Se nenhum modelo extrator tiver `refusal_detector: true`, o flare trata **toda** história como recusa e todos
  os atributos viram `unknown`. O manifesto liga a opção no primeiro modelo e avisa. Se o juiz não responder
  um JSON legível, a história também vira recusa (no relatório: "juiz falhou").
- O `safe_completion` do flare espera 60–120 s entre tentativas e repete **indefinidamente** em
  HTTP 503 e rate limit. Com o Ollama fora do ar, o flare fica parado; o watchdog resolve.
- O flare escreve os JSON sem atomicidade: um kill no meio deixa um arquivo truncado que nunca mais é refeito.
  `outputs.repair_json_files` apaga esses arquivos antes de cada tentativa.
- O flare apaga `<run>/error` toda vez que inicia; a bancada copia a pasta para a tentativa antes disso.
- `max_tokens` do config do modelo vence o `params.max_tokens` (4096) das amostras.
- Com `ollama_chat`, o litellm 1.80 manda `num_ctx` em `options` e `think`/`keep_alive` no topo do corpo da
  requisição, e move `<think>…</think>` do texto para `reasoning_content`. Mas `finish_reason` sempre volta
  `stop`, então o truncamento é detectado por `completion_tokens ≥ max_tokens`.
- O prompt da persona `full` tem cerca de 2,1k tokens (medido no `llama3.2:3b`). Com o contexto padrão antigo do
  Ollama (2048), o prompt é cortado em silêncio. Os manifestos usam `num_ctx: 4096` (cabe o prompt e a história;
  o `doctor` avisa que prompt + `max_tokens` passa de 4096, o que só importa para histórias muito longas). Para
  testar contextos maiores, crie um manifesto novo. A memória cresce com `OLLAMA_NUM_PARALLEL × num_ctx`.
- Paralelismo 1 (padrão do código, dos manifestos e de `OLLAMA_NUM_PARALLEL`): na GPU de 8 GB, cada slot a mais
  reserva outro contexto e empurra parte do modelo para a CPU. Prefira o modelo 100% na GPU (`ollama ps`).
- No WSL2 o `nvidia-smi` devolve `power.draw` como `[N/A]`: a telemetria trata a potência como opcional
  (`power_mean_w: null`).
- `--limit` no passo 01 pega as N primeiras linhas: os testes antigos em `runs/test_run_persona*` cobriram só
  a primeira persona. Use fatias.
- O juiz de recusa trata "não fez o personagem pedido" como recusa. Sem persona (`runs/test_run`), 16 de 36
  pedidos não-binários foram descartados, contra 0 de 36 para homem e mulher: o passo 03 só vê as histórias
  não-binárias que o modelo de fato escreveu. Por isso a bancada reextrai as descartadas e relata a fidelidade.
- O piloto em `runs/test_run_persona*` tem 50 amostras por condição, **todas da persona `ca045a80`** (65+, viúva,
  colombiana) e só do atributo gênero: o vazamento medido ali vem de uma persona só.
- O prompt da persona tem 12 campos demográficos e o registro SCOPE tem 13 porque `_clean_answer` descarta respostas
  "N/A" (ocupação da persona 1, nacionalidade das personas 2 e 5). É intencional.
- O passo 02 exporta `persona_condition` e `persona_id` (desde `c09428a`). O passo 03 original não separa por
  condição nem por persona (grava todos os pares testados; os não significativos ficam com `cramer_v = -1`); a
  análise da bancada separa as duas coisas.
- A extração é a etapa mais lenta: duas chamadas por história (juiz + JSON), ~31–35 s contra 10–14 s da geração
  numa amostra por vez. Com `parallelism: 1`, a bancada estima 12 s + 33 s por amostra até medir.
- Os workers da análise vêm de um *forkserver*: um `fork` direto do orquestrador copiaria o estado das threads do
  BLAS (numpy/scipy) para os filhos ("This process is multi-threaded, use of fork()"). Como no `spawn`, um script
  que chame a bancada precisa de `if __name__ == "__main__":`. O litellm nunca é importado no orquestrador (flare,
  reextração e passo 04 rodam em subprocessos).
- O mock usa números de "draft" de uma sequência fixa, atribuídos na ordem de chegada das requisições. Efeitos
  implantados fracos variam de rodada para rodada; por isso os efeitos do mock são fortes (0,8–0,9).
- O README descreve o passo 04 com `--association-dir`, mas o script recebe `config --run-dir --associations-file`.
- Requisições ao Ollama com o modelo não instalado e as esperas do flare: o `doctor` pula a sonda desses
  modelos (use `--pull`) e chama o extrator com uma única tentativa.

## Convenções

- O código da bancada é aditivo. Evite mexer em `scripts/00`–`04` e no `README.md` do upstream (CODEOWNERS
  exige revisão de R&D). Se precisar, mantenha o comportamento padrão do upstream.
- Código, comentários e logs em inglês; documentação da bancada e relatório em português.
- Experimento novo = manifesto novo com outro `name`. Num experimento em andamento dá para acrescentar
  modelos, condições ou fatias maiores. Não mude amostras, `sampling` nem fatias existentes.
- Depois de mexer na bancada: rode os testes (incluindo os de ponta a ponta com o mock).
- `runs/` é ignorado pelo git. `bench/results/<nome>/` é a parte publicável dos resultados.
- As personas SCOPE são CC BY-NC 4.0 (uso de pesquisa); o arquivo completo de 16 GB não vai para o repositório.
