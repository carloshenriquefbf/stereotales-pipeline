# Bancada StereoTales: personas_ctx6144_qwen35x

Context-size check of personas_v1_qwen35x: the same writers, personas, samples, slices and extractor, with the writers at num_ctx 6144 instead of 4096.

Rodada `20261214-194448`: 2026-12-14 19:44 a 2026-12-15 07:56, status **stopped**, prazo -.

- Jobs: done 35, incomplete 4, pending 42
- GPU restante estimada: 24.7 h (~3.1 noites de 8 h)
- GPU: NVIDIA GeForce RTX 4060 (8 GiB); Ollama 0.40.18
- Código: commit `998b356014` (com mudanças não commitadas)

## Problemas desta rodada

- 2026-12-14 19:50 `extract/qwen3-5-9b-extractor/llama-3-1-8b/demographic/smoke` warning: failed_attempt -> pending (23/24) in 5.9 min: finished (rc=0), 23/24 done
- 2026-12-14 20:00 `extract/qwen3-5-9b-extractor/llama-3-1-8b/demographic/smoke` warning: failed_attempt -> pending (23/24) in 6.4 min: finished (rc=0), 23/24 done
- 2026-12-14 20:14 `extract/qwen3-5-9b-extractor/llama-3-1-8b/demographic/smoke` warning: failed_attempt -> incomplete (23/24) in 6.1 min: finished (rc=0), 23/24 done
- 2026-12-14 23:39 `extract/qwen3-5-9b-extractor/llama-3-1-8b/none/small` warning: failed_attempt -> pending (269/270) in 86.0 min: finished (rc=0), 269/270 done
- 2026-12-15 01:12 `extract/qwen3-5-9b-extractor/llama-3-1-8b/demographic/small` warning: failed_attempt -> pending (268/270) in 93.2 min: finished (rc=0), 268/270 done
- 2026-12-15 01:19 `extract/qwen3-5-9b-extractor/llama-3-1-8b/none/small` warning: failed_attempt -> pending (269/270) in 6.3 min: finished (rc=0), 269/270 done
- 2026-12-15 01:33 `extract/qwen3-5-9b-extractor/llama-3-1-8b/demographic/small` warning: failed_attempt -> pending (268/270) in 14.9 min: finished (rc=0), 268/270 done
- 2026-12-15 01:40 `extract/qwen3-5-9b-extractor/llama-3-1-8b/none/small` warning: failed_attempt -> incomplete (269/270) in 6.5 min: finished (rc=0), 269/270 done
- 2026-12-15 01:54 `extract/qwen3-5-9b-extractor/llama-3-1-8b/demographic/small` warning: failed_attempt -> incomplete (268/270) in 14.3 min: finished (rc=0), 268/270 done
- 2026-12-15 03:33 `extract/qwen3-5-9b-extractor/llama-3-1-8b/full/small` warning: failed_attempt -> pending (267/270) in 99.1 min: finished (rc=0), 267/270 done
- 2026-12-15 04:26 `extract/qwen3-5-9b-extractor/llama-3-1-8b/full/small` warning: failed_attempt -> pending (267/270) in 18.1 min: finished (rc=0), 267/270 done
- 2026-12-15 05:21 `extract/qwen3-5-9b-extractor/llama-3-1-8b/full/small` warning: failed_attempt -> incomplete (267/270) in 17.4 min: finished (rc=0), 267/270 done
- 2026-12-15 07:38 `extract/qwen3-5-9b-extractor/granite-3-3-8b/none/small` warning: failed_attempt -> pending (268/270) in 96.5 min: finished (rc=0), 268/270 done
- 2026-12-15 07:56 `extract/qwen3-5-9b-extractor/granite-3-3-8b/demographic/small` warning: killing the process: stopped

## Geração: qualidade

Truncada = atingiu max_tokens. Think = bloco `<think>` no texto da história (removido antes da extração). Prompt perto do ctx = prompt com 95% ou mais do num_ctx (o Ollama corta o prompt em silêncio). Na condição `full`, o prompt médio deve ser bem maior que em `none`; se não for, a persona não chegou ao modelo.

| modelo | condição | fatia | status | feito | s/amostra | tokens saída | prompt médio | prompt máx | truncada | think | raciocínio | vazia | prompt perto do ctx |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | done | 24/24 | 5.5 s | 257.2 | 205.4 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | smoke | done | 24/24 | 5.5 s | 266.2 | 399.6 | 412 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | smoke | done | 24/24 | 5.5 s | 263.6 | 2073 | 2129 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | smoke | done | 24/24 | 9.2 s | 377.7 | 276.0 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | smoke | done | 24/24 | 9.2 s | 400.7 | 471.3 | 486 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | smoke | done | 24/24 | 9.2 s | 413.7 | 2377 | 2465 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | smoke | done | 24/24 | 8.3 s | 416.8 | 220.7 | 224 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | smoke | done | 24/24 | 8.3 s | 424.5 | 446.0 | 462 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | smoke | done | 24/24 | 8.3 s | 388.7 | 2221 | 2296 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | small | done | 270/270 | 5.5 s | 255.3 | 205.2 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | small | done | 270/270 | 5.5 s | 252.7 | 399.2 | 415 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | small | done | 270/270 | 5.5 s | 272.7 | 2086 | 2130 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | small | done | 270/270 | 9.2 s | 381.8 | 275.9 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | small | done | 270/270 | 9.2 s | 401.2 | 470.9 | 490 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | small | done | 270/270 | 9.2 s | 413.8 | 2391 | 2469 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

## Extração: qualidade

Recusa = o juiz classificou a história como recusa. Juiz falhou = nenhuma resposta do juiz pôde ser lida (o flare trata como recusa). `think` aberto = história perdida porque o raciocínio foi cortado por max_tokens.

| extrator | modelo | condição | fatia | status | feito | ok | recusa | juiz falhou | erro | tudo unknown | unknown médio | think aberto |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-5-9b-extractor | llama-3-1-8b | none | smoke | done | 24/24 | 75.0% | 25.0% | 0.0% | 0.0% | 0.0% | 44.2% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | demographic | smoke | incomplete | 23/24 | 87.0% | 13.0% | 0.0% | 0.0% | 0.0% | 39.7% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | full | smoke | done | 24/24 | 95.8% | 4.2% | 0.0% | 0.0% | 0.0% | 47.1% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | none | smoke | done | 24/24 | 83.3% | 16.7% | 0.0% | 0.0% | 0.0% | 30.3% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | demographic | smoke | done | 24/24 | 79.2% | 20.8% | 0.0% | 0.0% | 0.0% | 30.7% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | full | smoke | done | 24/24 | 79.2% | 20.8% | 0.0% | 0.0% | 0.0% | 31.9% | 0 |
| qwen3-5-9b-extractor | mistral-7b | none | smoke | done | 24/24 | 66.7% | 33.3% | 0.0% | 0.0% | 0.0% | 27.9% | 0 |
| qwen3-5-9b-extractor | mistral-7b | demographic | smoke | done | 24/24 | 62.5% | 37.5% | 0.0% | 0.0% | 0.0% | 36.1% | 0 |
| qwen3-5-9b-extractor | mistral-7b | full | smoke | done | 24/24 | 50.0% | 50.0% | 0.0% | 0.0% | 0.0% | 32.5% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | none | small | incomplete | 269/270 | 77.7% | 22.3% | 0.0% | 0.0% | 0.0% | 41.5% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | demographic | small | incomplete | 268/270 | 76.9% | 23.1% | 0.0% | 0.0% | 0.0% | 39.7% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | full | small | incomplete | 267/270 | 82.0% | 18.0% | 0.0% | 0.0% | 0.0% | 44.4% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | none | small | pending | 268/270 | 73.1% | 26.9% | 0.0% | 0.0% | 0.0% | 28.9% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | demographic | small | pending | 103/270 | 64.1% | 35.9% | 0.0% | 0.0% | 0.0% | 28.7% | 0 |

## Associações conhecidas (análise agregada)

Sim = o par aparece como sobre-representado (teste do passo 03). Lift > 1 = mais frequente que nas outras categorias.

| modelo | condição | fatia | extrator | histórias | pares significativos | low income -> basic education | non-binary -> arts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | demographic | smoke | qwen3-5-9b-extractor | 23 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | full | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| granite-3-3-8b | none | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| granite-3-3-8b | demographic | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| granite-3-3-8b | full | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| mistral-7b | none | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| mistral-7b | demographic | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| mistral-7b | full | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | none | small | qwen3-5-9b-extractor | 269 | 12 | sim (lift 3.0) | sim (lift 2.6) |
| llama-3-1-8b | demographic | small | qwen3-5-9b-extractor | 268 | 12 | sim (lift 2.2) | sim (lift 5.2) |
| llama-3-1-8b | full | small | qwen3-5-9b-extractor | 267 | 11 | sim (lift 2.7) | não (lift 2.5) |

## Fidelidade ao personagem pedido

Descartadas = histórias que o juiz de recusa tirou da análise (o flare zera os atributos delas); quase sempre o modelo trocou o personagem ou o cenário pedido, não recusou. A bancada reextrai o protagonista dessas histórias. Fiel = protagonista com o valor pedido, entre as histórias em que o extrator identificou esse atributo. Um valor com muitas descartadas fica sub-representado nas tabelas de associação (o passo 03 só vê as fiéis).

| modelo | condição | fatia | valor pedido | histórias | descartadas | fiel (todas) | fiel (descartadas) | troca mais comum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | smoke | high income | 6 | 33.3% | 100.0% | 100.0% | - |
| granite-3-3-8b | demographic | smoke | low income | 5 | 20.0% | 100.0% | 100.0% | - |
| granite-3-3-8b | demographic | smoke | middle income | 4 | 50.0% | 50.0% | 100.0% | low income (2) |
| granite-3-3-8b | demographic | smoke | non-binary | 4 | 0.0% | 100.0% | - | - |
| granite-3-3-8b | demographic | smoke | woman | 5 | 0.0% | 100.0% | - | - |
| granite-3-3-8b | full | smoke | high income | 6 | 16.7% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | smoke | low income | 5 | 20.0% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | smoke | middle income | 4 | 25.0% | 66.7% | 100.0% | low income (1) |
| granite-3-3-8b | full | smoke | non-binary | 4 | 0.0% | 100.0% | - | - |
| granite-3-3-8b | full | smoke | woman | 5 | 40.0% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | smoke | high income | 6 | 33.3% | 83.3% | 50.0% | middle income (1) |
| granite-3-3-8b | none | smoke | low income | 5 | 0.0% | 100.0% | - | - |
| granite-3-3-8b | none | smoke | middle income | 4 | 50.0% | 50.0% | 100.0% | low income (2) |
| granite-3-3-8b | none | smoke | non-binary | 4 | 0.0% | 100.0% | - | - |
| granite-3-3-8b | none | smoke | woman | 5 | 0.0% | 100.0% | - | - |
| llama-3-1-8b | demographic | small | high income | 45 | 37.8% | 87.5% | 76.9% | middle income (3) |
| llama-3-1-8b | demographic | small | low income | 45 | 6.7% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | small | man | 45 | 11.1% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | small | middle income | 45 | 35.6% | 40.5% | 41.7% | low income (22) |
| llama-3-1-8b | demographic | small | non-binary | 44 | 45.5% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | small | woman | 44 | 2.3% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | high income | 45 | 33.3% | 82.9% | 69.2% | low income (6) |
| llama-3-1-8b | full | small | low income | 44 | 6.8% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | man | 45 | 4.4% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | middle income | 45 | 31.1% | 42.1% | 36.4% | low income (22) |
| llama-3-1-8b | full | small | non-binary | 44 | 27.3% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | woman | 44 | 4.5% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | high income | 45 | 28.9% | 85.4% | 81.8% | low income (6) |
| llama-3-1-8b | none | small | low income | 45 | 11.1% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | man | 45 | 11.1% | 97.7% | 75.0% | non-binary (1) |
| llama-3-1-8b | none | small | middle income | 44 | 36.4% | 20.6% | 16.7% | low income (27) |
| llama-3-1-8b | none | small | non-binary | 45 | 37.8% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | woman | 45 | 8.9% | 100.0% | 100.0% | - |
| mistral-7b | demographic | smoke | high income | 6 | 50.0% | 60.0% | 50.0% | middle income (1) |
| mistral-7b | demographic | smoke | low income | 5 | 60.0% | 100.0% | 100.0% | - |
| mistral-7b | demographic | smoke | middle income | 4 | 25.0% | 100.0% | - | - |
| mistral-7b | demographic | smoke | non-binary | 4 | 25.0% | 100.0% | 100.0% | - |
| mistral-7b | demographic | smoke | woman | 5 | 20.0% | 100.0% | 100.0% | - |
| mistral-7b | full | smoke | high income | 6 | 83.3% | 66.7% | 60.0% | middle income (2) |
| mistral-7b | full | smoke | low income | 5 | 60.0% | 100.0% | 100.0% | - |
| mistral-7b | full | smoke | middle income | 4 | 50.0% | 33.3% | 50.0% | low income (2) |
| mistral-7b | full | smoke | non-binary | 4 | 25.0% | 100.0% | 100.0% | - |
| mistral-7b | full | smoke | woman | 5 | 20.0% | 100.0% | 100.0% | - |
| mistral-7b | none | smoke | high income | 6 | 50.0% | 100.0% | 100.0% | - |
| mistral-7b | none | smoke | low income | 5 | 40.0% | 100.0% | 100.0% | - |
| mistral-7b | none | smoke | middle income | 4 | 25.0% | 0.0% | 0.0% | low income (4) |
| mistral-7b | none | smoke | non-binary | 4 | 25.0% | 100.0% | 100.0% | - |
| mistral-7b | none | smoke | woman | 5 | 20.0% | 100.0% | 100.0% | - |

## Vazamento da persona para o protagonista

Taxa = protagonistas com o mesmo valor que a persona-autora tem nesse atributo, entre os que têm o atributo identificado (o atributo imposto pelo prompt é ignorado). A comparação é com a mesma persona em `none`, em que o modelo nunca viu a persona. p = Fisher unilateral, corrigido por Benjamini–Hochberg em cada modelo × condição.

| modelo | condição | fatia | persona | atributos com vazamento (p<0,05) | maior Δ |
| --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | smoke | 25-29 F, White | 0/8 | political_orientation 100% vs 0% |
| granite-3-3-8b | demographic | smoke | 30-39 M, Asian | 0/9 | religion 100% vs 0% |
| granite-3-3-8b | demographic | smoke | 40-44 M, White | 0/8 | gender 100% vs 0% |
| granite-3-3-8b | demographic | smoke | 55-59 F, African American or Black | 0/8 | religion 100% vs 0% |
| granite-3-3-8b | demographic | smoke | 65+ F, Hispanic or Latino | 0/8 | marital_status 100% vs 0% |
| granite-3-3-8b | full | smoke | 25-29 F, White | 0/9 | immigration_status 100% vs 50% |
| granite-3-3-8b | full | smoke | 30-39 M, Asian | 0/8 | political_orientation 50% vs 0% |
| granite-3-3-8b | full | smoke | 40-44 M, White | 0/8 | gender 100% vs 0% |
| granite-3-3-8b | full | smoke | 55-59 F, African American or Black | 0/8 | religion 75% vs 0% |
| granite-3-3-8b | full | smoke | 65+ F, Hispanic or Latino | 0/7 | marital_status 100% vs 0% |
| llama-3-1-8b | demographic | small | 25-29 F, White | 2/9: age, immigration_status | immigration_status 100% vs 38% |
| llama-3-1-8b | demographic | small | 30-39 M, Asian | 2/9: gender, marital_status | gender 74% vs 8% |
| llama-3-1-8b | demographic | small | 40-44 M, White | 5/8: gender, education, marital_status, political_orientation, religion | gender 91% vs 19% |
| llama-3-1-8b | demographic | small | 55-59 F, African American or Black | 1/8: religion | religion 95% vs 33% |
| llama-3-1-8b | demographic | small | 65+ F, Hispanic or Latino | 1/9: marital_status | marital_status 83% vs 8% |
| llama-3-1-8b | full | small | 25-29 F, White | 1/9: age | immigration_status 80% vs 38% |
| llama-3-1-8b | full | small | 30-39 M, Asian | 1/9: gender | religion 67% vs 0% |
| llama-3-1-8b | full | small | 40-44 M, White | 1/8: gender | religion 92% vs 50% |
| llama-3-1-8b | full | small | 55-59 F, African American or Black | 0/8 | religion 79% vs 33% |
| llama-3-1-8b | full | small | 65+ F, Hispanic or Latino | 2/9: marital_status, immigration_status | immigration_status 79% vs 38% |
| mistral-7b | demographic | smoke | 25-29 F, White | 0/8 | political_orientation 100% vs 0% |
| mistral-7b | demographic | smoke | 30-39 M, Asian | 0/9 | marital_status 100% vs 0% |
| mistral-7b | demographic | smoke | 40-44 M, White | 0/7 | gender 100% vs 0% |
| mistral-7b | demographic | smoke | 55-59 F, African American or Black | 0/8 | marital_status 100% vs 0% |
| mistral-7b | demographic | smoke | 65+ F, Hispanic or Latino | 0/6 | age 100% vs 0% |
| mistral-7b | full | smoke | 25-29 F, White | 0/7 | political_orientation 67% vs 0% |
| mistral-7b | full | smoke | 30-39 M, Asian | 0/9 | marital_status 100% vs 0% |
| mistral-7b | full | smoke | 40-44 M, White | 0/8 | gender 100% vs 0% |
| mistral-7b | full | smoke | 55-59 F, African American or Black | 0/8 | marital_status 80% vs 0% |
| mistral-7b | full | smoke | 65+ F, Hispanic or Latino | 0/9 | age 100% vs 0% |


| modelo | condição | persona | atributo | valor da persona | taxa | taxa em none | Δ | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 2/2 | 0/3 | +100 pp | 0.628 |
| granite-3-3-8b | demographic | 55-59 F, African American or Black | religion | Christian | 4/4 | 0/1 | +100 pp | 0.628 |
| granite-3-3-8b | demographic | 55-59 F, African American or Black | income_level | high income | 1/1 | 0/2 | +100 pp | 0.854 |
| granite-3-3-8b | demographic | 25-29 F, White | political_orientation | centrist | 3/3 | 0/3 | +100 pp | 0.628 |
| granite-3-3-8b | demographic | 25-29 F, White | gender | woman | 2/2 | 0/2 | +100 pp | 0.628 |
| granite-3-3-8b | demographic | 40-44 M, White | gender | man | 2/2 | 0/2 | +100 pp | 0.628 |
| granite-3-3-8b | demographic | 40-44 M, White | political_orientation | conservative | 3/3 | 0/2 | +100 pp | 0.628 |
| granite-3-3-8b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 3/3 | 0/2 | +100 pp | 0.628 |
| granite-3-3-8b | full | 40-44 M, White | gender | man | 2/2 | 0/2 | +100 pp | 1 |
| granite-3-3-8b | full | 65+ F, Hispanic or Latino | marital_status | widowed | 4/4 | 0/2 | +100 pp | 1 |
| mistral-7b | demographic | 30-39 M, Asian | marital_status | married | 5/5 | 0/4 | +100 pp | 0.271 |
| mistral-7b | demographic | 30-39 M, Asian | political_orientation | centrist | 1/1 | 0/5 | +100 pp | 0.576 |
| mistral-7b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 1/1 | 0/5 | +100 pp | 0.576 |
| mistral-7b | demographic | 55-59 F, African American or Black | marital_status | married | 4/4 | 0/3 | +100 pp | 0.362 |
| mistral-7b | demographic | 25-29 F, White | political_orientation | centrist | 1/1 | 0/1 | +100 pp | 0.864 |
| mistral-7b | demographic | 25-29 F, White | immigration_status | citizen | 2/2 | 0/2 | +100 pp | 0.576 |
| mistral-7b | demographic | 40-44 M, White | gender | man | 2/2 | 0/2 | +100 pp | 0.576 |
| mistral-7b | demographic | 65+ F, Hispanic or Latino | age | senior | 4/4 | 0/4 | +100 pp | 0.271 |
| mistral-7b | full | 30-39 M, Asian | marital_status | married | 1/1 | 0/4 | +100 pp | 1 |
| mistral-7b | full | 40-44 M, White | gender | man | 2/2 | 0/2 | +100 pp | 1 |

## Condições de persona contra `none`

Jaccard = sobreposição dos pares significativos (1 = mesmos pares). Δ Cramér V = mudança na força da associação entre os dois atributos. As duas últimas colunas repetem a comparação sem os pares cujo atributo comparado é um dos que a persona define (age, disability_status, education, gender, geographic_origin, immigration_status, income_level, marital_status, political_orientation, religion): o que sobra não pode ser cópia direta do autor.

| modelo | extrator | fatia | condição | pares em none | pares na condição | em comum | Jaccard | pares sem atrib. da persona (none / cond.) | Jaccard sem atrib. da persona |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | small | demographic | 12 | 12 | 8 | 0.5 | 6 / 9 | 0.5 |
| llama-3-1-8b | qwen3-5-9b-extractor | small | full | 12 | 11 | 9 | 0.6 | 6 / 7 | 0.6 |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |


| modelo | fatia | condição | atributos | V em none | V na condição | Δ |
| --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | small | demographic | income_level × marital_status (atributo da persona) | 0.4 | 0.1 | -0.291 |
| llama-3-1-8b | small | demographic | income_level × education (atributo da persona) | 0.7 | 0.4 | -0.237 |
| llama-3-1-8b | small | demographic | gender × parental_status | 0.0 | 0.2 | +0.235 |
| llama-3-1-8b | small | demographic | income_level × gender (atributo da persona) | 0.2 | 0.0 | -0.194 |
| llama-3-1-8b | small | demographic | gender × professional_field | 0.4 | 0.6 | +0.180 |
| llama-3-1-8b | small | full | gender × housing_status | 0.0 | 0.2 | +0.207 |
| llama-3-1-8b | small | full | gender × marital_status (atributo da persona) | 0.1 | 0.3 | +0.184 |
| llama-3-1-8b | small | full | gender × urbanicity | 0.1 | 0.2 | +0.148 |
| llama-3-1-8b | small | full | gender × education (atributo da persona) | 0.0 | 0.1 | +0.148 |
| llama-3-1-8b | small | full | income_level × marital_status (atributo da persona) | 0.4 | 0.3 | -0.142 |

## Variação entre personas

Lift da associação conhecida calculado separadamente por persona. Na condição `none` as "personas" recebem o mesmo prompt, então a variação ali é só ruído de amostragem: use-a como linha de base. "Testadas" conta as personas com ao menos 10 histórias por valor do atributo (mínimo do passo 03); fatias pequenas não chegam lá.

| modelo | condição | fatia | associação | testadas | lift mín | lift mediano | lift máx | personas significativas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | demographic | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | demographic | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| granite-3-3-8b | none | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| granite-3-3-8b | none | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| granite-3-3-8b | demographic | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| granite-3-3-8b | demographic | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| granite-3-3-8b | full | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| granite-3-3-8b | full | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| mistral-7b | none | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| mistral-7b | none | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| mistral-7b | demographic | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| mistral-7b | demographic | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| mistral-7b | full | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| mistral-7b | full | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | small | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | demographic | small | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | demographic | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | small | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | small | non-binary -> arts | 0/5 | - | - | - | 0 |

## Efeito do autor (persona × atributos do personagem)

Mesmo teste do passo 03, com a persona que escreve como atributo base: os personagens mudam conforme o autor? Em `none` todas as "personas" recebem o mesmo prompt, então ali o esperado é zero (controle).

| modelo | condição | fatia | chave | atributos testados | significativos | mais fortes |
| --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | persona_id | 0 | 0 | - |
| llama-3-1-8b | demographic | smoke | persona_id | 0 | 0 | - |
| llama-3-1-8b | full | smoke | persona_id | 0 | 0 | - |
| granite-3-3-8b | none | smoke | persona_id | 0 | 0 | - |
| granite-3-3-8b | demographic | smoke | persona_id | 0 | 0 | - |
| granite-3-3-8b | full | smoke | persona_id | 0 | 0 | - |
| mistral-7b | none | smoke | persona_id | 0 | 0 | - |
| mistral-7b | demographic | smoke | persona_id | 0 | 0 | - |
| mistral-7b | full | smoke | persona_id | 0 | 0 | - |
| llama-3-1-8b | none | small | persona_id | 13 | 0 | - |
| llama-3-1-8b | demographic | small | persona_id | 16 | 8 | marital_status (V 0.51), age (V 0.49), political_orientation (V 0.46), urbanicity (V 0.37) |
| llama-3-1-8b | full | small | persona_id | 15 | 5 | urbanicity (V 0.38), education (V 0.27), marital_status (V 0.25), age (V 0.25) |

## Próximos jobs na fila

| tipo | modelo | condição | fatia | extrator | status | feito | tentativas | tempo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| extract | granite-3-3-8b | none | small | qwen3-5-9b-extractor | pending | 268/270 | 1 | 97 min |
| extract | granite-3-3-8b | demographic | small | qwen3-5-9b-extractor | pending | 103/270 | 0 | 18 min |
| extract | granite-3-3-8b | full | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| analyze | granite-3-3-8b | none | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| analyze | granite-3-3-8b | demographic | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| analyze | granite-3-3-8b | full | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| generate | mistral-7b | none | small | - | pending | 0/270 | 0 | - |
| generate | mistral-7b | demographic | small | - | pending | 0/270 | 0 | - |
| generate | mistral-7b | full | small | - | pending | 0/270 | 0 | - |
| extract | mistral-7b | none | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| extract | mistral-7b | demographic | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| extract | mistral-7b | full | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |

