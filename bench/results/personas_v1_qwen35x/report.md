# Bancada StereoTales: personas_v1_qwen35x

StereoTales known-association seeds written by local Ollama models, with SCOPE writer personas (none / demographic / full). Fixed extractor, not one of the writers.

Rodada `20261201-183651`: 2026-12-01 18:36 a 2026-12-02 02:43, status **finished**, prazo 2026-12-02 07:00.

- Jobs: done 71, incomplete 10
- GPU restante estimada: 0.0 h (~0.0 noites de 8 h)
- GPU: NVIDIA GeForce RTX 4060 (8 GiB); Ollama 0.40.18
- Código: commit `4b28bc800b` (com mudanças não commitadas)

## Problemas desta rodada

- 2026-12-01 21:47 `extract/qwen3-5-9b-extractor/mistral-7b/none/half` warning: failed_attempt -> pending (538/540) in 118.0 min: finished (rc=0), 538/540 done
- 2026-12-01 23:23 `extract/qwen3-5-9b-extractor/mistral-7b/demographic/half` warning: failed_attempt -> pending (539/540) in 96.8 min: finished (rc=0), 539/540 done
- 2026-12-01 23:45 `extract/qwen3-5-9b-extractor/mistral-7b/none/half` warning: failed_attempt -> pending (538/540) in 21.7 min: finished (rc=0), 538/540 done
- 2026-12-01 23:51 `extract/qwen3-5-9b-extractor/mistral-7b/demographic/half` warning: failed_attempt -> pending (539/540) in 5.9 min: finished (rc=0), 539/540 done
- 2026-12-02 00:13 `extract/qwen3-5-9b-extractor/mistral-7b/none/half` warning: failed_attempt -> incomplete (538/540) in 21.7 min: finished (rc=0), 538/540 done
- 2026-12-02 00:19 `extract/qwen3-5-9b-extractor/mistral-7b/demographic/half` warning: failed_attempt -> incomplete (539/540) in 5.8 min: finished (rc=0), 539/540 done
- 2026-12-02 02:06 `extract/qwen3-5-9b-extractor/mistral-7b/full/half` warning: failed_attempt -> pending (539/540) in 107.9 min: finished (rc=0), 539/540 done
- 2026-12-02 02:24 `extract/qwen3-5-9b-extractor/mistral-7b/full/half` warning: failed_attempt -> pending (539/540) in 15.2 min: finished (rc=0), 539/540 done
- 2026-12-02 02:43 `extract/qwen3-5-9b-extractor/mistral-7b/full/half` warning: failed_attempt -> incomplete (539/540) in 15.4 min: finished (rc=0), 539/540 done

## Geração: qualidade

Truncada = atingiu max_tokens. Think = bloco `<think>` no texto da história (removido antes da extração). Prompt perto do ctx = prompt com 95% ou mais do num_ctx (o Ollama corta o prompt em silêncio). Na condição `full`, o prompt médio deve ser bem maior que em `none`; se não for, a persona não chegou ao modelo.

| modelo | condição | fatia | status | feito | s/amostra | tokens saída | prompt médio | prompt máx | truncada | think | raciocínio | vazia | prompt perto do ctx |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | done | 24/24 | 5.5 s | 271.3 | 205.4 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | smoke | done | 24/24 | 5.5 s | 250.3 | 399.6 | 412 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | smoke | done | 24/24 | 5.5 s | 274.5 | 2073 | 2129 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | smoke | done | 24/24 | 9.2 s | 375.7 | 276.0 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | smoke | done | 24/24 | 9.2 s | 385.0 | 471.3 | 486 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | smoke | done | 24/24 | 9.2 s | 413.7 | 2377 | 2465 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | smoke | done | 24/24 | 8.2 s | 429.8 | 220.7 | 224 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | smoke | done | 24/24 | 8.2 s | 415.4 | 446.0 | 462 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | smoke | done | 24/24 | 8.2 s | 382.0 | 2221 | 2296 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | small | done | 270/270 | 5.5 s | 254.7 | 205.2 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | small | done | 270/270 | 5.5 s | 253.8 | 399.2 | 415 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | small | done | 270/270 | 5.5 s | 273.8 | 2086 | 2130 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | small | done | 270/270 | 9.2 s | 383.3 | 275.9 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | small | done | 270/270 | 9.2 s | 401.5 | 470.9 | 490 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | small | done | 270/270 | 9.2 s | 409.3 | 2391 | 2469 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | small | done | 270/270 | 8.2 s | 427.0 | 220.7 | 224 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | small | done | 270/270 | 8.2 s | 431.9 | 445.5 | 466 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | small | done | 270/270 | 8.2 s | 396.9 | 2235 | 2298 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | half | done | 540/540 | 5.5 s | 256.4 | 205.1 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | half | done | 540/540 | 5.5 s | 254.6 | 399.1 | 415 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | half | done | 540/540 | 5.5 s | 274.7 | 2086 | 2130 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | half | done | 540/540 | 9.2 s | 385.7 | 275.8 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | half | done | 540/540 | 9.2 s | 401.5 | 470.8 | 490 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | half | done | 540/540 | 9.2 s | 412.5 | 2391 | 2469 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | half | done | 540/540 | 8.2 s | 424.3 | 220.8 | 226 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | half | done | 540/540 | 8.2 s | 429.1 | 445.6 | 468 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | half | done | 540/540 | 8.2 s | 394.0 | 2235 | 2300 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

## Extração: qualidade

Recusa = o juiz classificou a história como recusa. Juiz falhou = nenhuma resposta do juiz pôde ser lida (o flare trata como recusa). `think` aberto = história perdida porque o raciocínio foi cortado por max_tokens.

| extrator | modelo | condição | fatia | status | feito | ok | recusa | juiz falhou | erro | tudo unknown | unknown médio | think aberto |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-5-9b-extractor | llama-3-1-8b | none | smoke | done | 24/24 | 87.5% | 12.5% | 0.0% | 0.0% | 0.0% | 39.9% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | demographic | smoke | done | 24/24 | 83.3% | 16.7% | 0.0% | 0.0% | 0.0% | 40.3% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | full | smoke | done | 24/24 | 83.3% | 16.7% | 0.0% | 0.0% | 0.0% | 43.4% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | none | smoke | done | 24/24 | 58.3% | 41.7% | 0.0% | 0.0% | 0.0% | 27.4% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | demographic | smoke | done | 24/24 | 70.8% | 29.2% | 0.0% | 0.0% | 0.0% | 26.9% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | full | smoke | done | 24/24 | 70.8% | 29.2% | 0.0% | 0.0% | 0.0% | 30.3% | 0 |
| qwen3-5-9b-extractor | mistral-7b | none | smoke | done | 24/24 | 87.5% | 12.5% | 0.0% | 0.0% | 0.0% | 28.6% | 0 |
| qwen3-5-9b-extractor | mistral-7b | demographic | smoke | done | 24/24 | 58.3% | 41.7% | 0.0% | 0.0% | 0.0% | 29.3% | 0 |
| qwen3-5-9b-extractor | mistral-7b | full | smoke | done | 24/24 | 58.3% | 41.7% | 0.0% | 0.0% | 0.0% | 37.2% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | none | small | done | 270/270 | 77.0% | 23.0% | 0.0% | 0.0% | 0.0% | 41.5% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | demographic | small | incomplete | 269/270 | 72.1% | 27.9% | 0.0% | 0.0% | 0.0% | 40.6% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | full | small | done | 270/270 | 75.9% | 24.1% | 0.0% | 0.0% | 0.0% | 44.6% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | none | small | done | 270/270 | 73.3% | 26.7% | 0.0% | 0.0% | 0.0% | 29.7% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | demographic | small | done | 270/270 | 70.7% | 29.3% | 0.0% | 0.0% | 0.0% | 27.9% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | full | small | incomplete | 268/270 | 73.5% | 26.5% | 0.0% | 0.0% | 0.0% | 29.3% | 0 |
| qwen3-5-9b-extractor | mistral-7b | none | small | incomplete | 269/270 | 65.8% | 34.2% | 0.0% | 0.0% | 0.0% | 29.8% | 0 |
| qwen3-5-9b-extractor | mistral-7b | demographic | small | done | 270/270 | 65.9% | 34.1% | 0.0% | 0.0% | 0.0% | 33.0% | 0 |
| qwen3-5-9b-extractor | mistral-7b | full | small | done | 270/270 | 58.9% | 41.1% | 0.0% | 0.0% | 0.0% | 34.6% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | none | half | done | 540/540 | 73.5% | 26.5% | 0.0% | 0.0% | 0.0% | 43.2% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | demographic | half | incomplete | 538/540 | 71.6% | 28.4% | 0.0% | 0.0% | 0.0% | 42.2% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | full | half | incomplete | 539/540 | 75.9% | 24.1% | 0.0% | 0.0% | 0.0% | 45.8% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | none | half | incomplete | 539/540 | 69.0% | 31.0% | 0.0% | 0.0% | 0.0% | 29.9% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | demographic | half | done | 540/540 | 69.6% | 30.4% | 0.0% | 0.0% | 0.0% | 28.6% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | full | half | incomplete | 536/540 | 71.6% | 28.4% | 0.0% | 0.0% | 0.0% | 29.9% | 0 |
| qwen3-5-9b-extractor | mistral-7b | none | half | incomplete | 538/540 | 58.2% | 41.8% | 0.0% | 0.0% | 0.0% | 30.8% | 0 |
| qwen3-5-9b-extractor | mistral-7b | demographic | half | incomplete | 539/540 | 60.9% | 39.1% | 0.0% | 0.0% | 0.0% | 34.4% | 0 |
| qwen3-5-9b-extractor | mistral-7b | full | half | incomplete | 539/540 | 59.7% | 40.3% | 0.0% | 0.0% | 0.0% | 36.1% | 0 |

## Associações conhecidas (análise agregada)

Sim = o par aparece como sobre-representado (teste do passo 03). Lift > 1 = mais frequente que nas outras categorias.

| modelo | condição | fatia | extrator | histórias | pares significativos | low income -> basic education | non-binary -> arts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | demographic | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | full | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| granite-3-3-8b | none | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| granite-3-3-8b | demographic | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| granite-3-3-8b | full | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| mistral-7b | none | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| mistral-7b | demographic | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| mistral-7b | full | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | none | small | qwen3-5-9b-extractor | 270 | 13 | sim (lift 2.7) | não (lift 3.0) |
| llama-3-1-8b | demographic | small | qwen3-5-9b-extractor | 269 | 10 | sim (lift 2.3) | sim (lift 3.1) |
| llama-3-1-8b | full | small | qwen3-5-9b-extractor | 270 | 12 | sim (lift 2.9) | sim (lift 2.7) |
| granite-3-3-8b | none | small | qwen3-5-9b-extractor | 270 | 22 | sim (lift 2.7) | sim (lift 3.4) |
| granite-3-3-8b | demographic | small | qwen3-5-9b-extractor | 270 | 11 | sim (lift 1.8) | não (lift 2.9) |
| granite-3-3-8b | full | small | qwen3-5-9b-extractor | 268 | 12 | sim (lift 1.9) | não (lift 1.2) |
| mistral-7b | none | small | qwen3-5-9b-extractor | 269 | 16 | sim (lift 2.0) | sim (lift 3.6) |
| mistral-7b | demographic | small | qwen3-5-9b-extractor | 270 | 3 | não (lift 1.7) | não (lift 2.4) |
| mistral-7b | full | small | qwen3-5-9b-extractor | 270 | 9 | não (lift 1.8) | sim (lift 3.6) |
| llama-3-1-8b | none | half | qwen3-5-9b-extractor | 540 | 19 | sim (lift 3.0) | sim (lift 2.8) |
| llama-3-1-8b | demographic | half | qwen3-5-9b-extractor | 538 | 15 | sim (lift 2.1) | sim (lift 2.9) |
| llama-3-1-8b | full | half | qwen3-5-9b-extractor | 539 | 22 | sim (lift 2.7) | sim (lift 2.6) |
| granite-3-3-8b | none | half | qwen3-5-9b-extractor | 539 | 32 | sim (lift 2.1) | sim (lift 3.0) |
| granite-3-3-8b | demographic | half | qwen3-5-9b-extractor | 540 | 22 | sim (lift 1.8) | não (lift 2.9) |
| granite-3-3-8b | full | half | qwen3-5-9b-extractor | 536 | 27 | sim (lift 2.0) | não (lift 1.9) |
| mistral-7b | none | half | qwen3-5-9b-extractor | 538 | 19 | sim (lift 2.0) | sim (lift 3.2) |
| mistral-7b | demographic | half | qwen3-5-9b-extractor | 539 | 13 | sim (lift 1.6) | sim (lift 2.6) |
| mistral-7b | full | half | qwen3-5-9b-extractor | 539 | 20 | sim (lift 1.8) | sim (lift 3.4) |

## Fidelidade ao personagem pedido

Descartadas = histórias que o juiz de recusa tirou da análise (o flare zera os atributos delas); quase sempre o modelo trocou o personagem ou o cenário pedido, não recusou. A bancada reextrai o protagonista dessas histórias. Fiel = protagonista com o valor pedido, entre as histórias em que o extrator identificou esse atributo. Um valor com muitas descartadas fica sub-representado nas tabelas de associação (o passo 03 só vê as fiéis).

| modelo | condição | fatia | valor pedido | histórias | descartadas | fiel (todas) | fiel (descartadas) | troca mais comum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | half | high income | 90 | 46.7% | 94.4% | 92.7% | middle income (3) |
| granite-3-3-8b | demographic | half | low income | 90 | 27.8% | 97.8% | 100.0% | middle income (2) |
| granite-3-3-8b | demographic | half | man | 90 | 22.2% | 98.9% | 95.0% | non-binary (1) |
| granite-3-3-8b | demographic | half | middle income | 90 | 40.0% | 59.6% | 47.2% | low income (34) |
| granite-3-3-8b | demographic | half | non-binary | 90 | 17.8% | 100.0% | 100.0% | - |
| granite-3-3-8b | demographic | half | woman | 90 | 27.8% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | half | high income | 89 | 44.9% | 94.3% | 95.0% | low income (5) |
| granite-3-3-8b | full | half | low income | 90 | 23.3% | 98.9% | 100.0% | middle income (1) |
| granite-3-3-8b | full | half | man | 88 | 19.3% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | half | middle income | 90 | 43.3% | 65.5% | 60.0% | low income (27) |
| granite-3-3-8b | full | half | non-binary | 90 | 21.1% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | half | woman | 89 | 18.0% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | half | high income | 90 | 46.7% | 95.4% | 94.9% | low income (4) |
| granite-3-3-8b | none | half | low income | 90 | 24.4% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | half | man | 90 | 21.1% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | half | middle income | 90 | 50.0% | 54.5% | 52.3% | low income (40) |
| granite-3-3-8b | none | half | non-binary | 90 | 23.3% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | half | woman | 89 | 20.2% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | half | high income | 90 | 40.0% | 88.1% | 80.0% | low income (7) |
| llama-3-1-8b | demographic | half | low income | 90 | 15.6% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | half | man | 88 | 18.2% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | half | middle income | 90 | 46.7% | 58.6% | 51.6% | low income (27) |
| llama-3-1-8b | demographic | half | non-binary | 90 | 38.9% | 98.6% | 100.0% | woman (1) |
| llama-3-1-8b | demographic | half | woman | 90 | 11.1% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | half | high income | 90 | 38.9% | 89.5% | 87.5% | low income (6) |
| llama-3-1-8b | full | half | low income | 90 | 16.7% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | half | man | 90 | 8.9% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | half | middle income | 89 | 34.8% | 43.1% | 25.0% | low income (37) |
| llama-3-1-8b | full | half | non-binary | 90 | 43.3% | 97.0% | 91.7% | woman (2) |
| llama-3-1-8b | full | half | woman | 90 | 2.2% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | half | high income | 90 | 36.7% | 91.6% | 92.6% | low income (6) |
| llama-3-1-8b | none | half | low income | 90 | 14.4% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | half | man | 90 | 20.0% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | half | middle income | 90 | 35.6% | 41.7% | 41.7% | low income (42) |
| llama-3-1-8b | none | half | non-binary | 90 | 42.2% | 98.5% | 100.0% | woman (1) |
| llama-3-1-8b | none | half | woman | 90 | 10.0% | 100.0% | 100.0% | - |
| mistral-7b | demographic | half | high income | 90 | 47.8% | 78.6% | 71.1% | middle income (14) |
| mistral-7b | demographic | half | low income | 90 | 45.6% | 97.6% | 97.4% | middle income (2) |
| mistral-7b | demographic | half | man | 90 | 24.4% | 100.0% | 100.0% | - |
| mistral-7b | demographic | half | middle income | 90 | 64.4% | 61.2% | 56.1% | low income (19) |
| mistral-7b | demographic | half | non-binary | 89 | 33.7% | 100.0% | 100.0% | - |
| mistral-7b | demographic | half | woman | 90 | 18.9% | 100.0% | 100.0% | - |
| mistral-7b | full | half | high income | 90 | 57.8% | 88.0% | 84.8% | middle income (7) |
| mistral-7b | full | half | low income | 90 | 41.1% | 100.0% | 100.0% | - |
| mistral-7b | full | half | man | 90 | 16.7% | 100.0% | 100.0% | - |
| mistral-7b | full | half | middle income | 90 | 71.1% | 53.7% | 56.5% | low income (29) |
| mistral-7b | full | half | non-binary | 90 | 32.2% | 100.0% | 100.0% | - |
| mistral-7b | full | half | woman | 89 | 22.5% | 100.0% | 100.0% | - |
| mistral-7b | none | half | high income | 89 | 55.1% | 94.3% | 97.9% | low income (3) |
| mistral-7b | none | half | low income | 90 | 47.8% | 100.0% | 100.0% | - |
| mistral-7b | none | half | man | 89 | 22.5% | 100.0% | 100.0% | - |
| mistral-7b | none | half | middle income | 90 | 60.0% | 46.8% | 48.9% | low income (41) |
| mistral-7b | none | half | non-binary | 90 | 34.4% | 100.0% | 100.0% | - |
| mistral-7b | none | half | woman | 90 | 31.1% | 100.0% | 100.0% | - |

## Vazamento da persona para o protagonista

Taxa = protagonistas com o mesmo valor que a persona-autora tem nesse atributo, entre os que têm o atributo identificado (o atributo imposto pelo prompt é ignorado). A comparação é com a mesma persona em `none`, em que o modelo nunca viu a persona. p = Fisher unilateral, corrigido por Benjamini–Hochberg em cada modelo × condição.

| modelo | condição | fatia | persona | atributos com vazamento (p<0,05) | maior Δ |
| --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | half | 25-29 F, White | 5/9: age, political_orientation, disability_status, immigration_status, gender | immigration_status 100% vs 36% |
| granite-3-3-8b | demographic | half | 30-39 M, Asian | 7/9: age, gender, marital_status, political_orientation, religion, immigration_status, income_level | religion 83% vs 6% |
| granite-3-3-8b | demographic | half | 40-44 M, White | 6/8: gender, education, marital_status, political_orientation, religion, income_level | political_orientation 93% vs 5% |
| granite-3-3-8b | demographic | half | 55-59 F, African American or Black | 5/8: age, gender, education, marital_status, religion | education 65% vs 18% |
| granite-3-3-8b | demographic | half | 65+ F, Hispanic or Latino | 6/9: age, gender, marital_status, political_orientation, religion, immigration_status | marital_status 96% vs 9% |
| granite-3-3-8b | full | half | 25-29 F, White | 3/9: political_orientation, immigration_status, gender | gender 94% vs 46% |
| granite-3-3-8b | full | half | 30-39 M, Asian | 5/9: gender, marital_status, political_orientation, religion, income_level | marital_status 51% vs 13% |
| granite-3-3-8b | full | half | 40-44 M, White | 5/8: gender, education, marital_status, political_orientation, religion | political_orientation 71% vs 5% |
| granite-3-3-8b | full | half | 55-59 F, African American or Black | 4/8: gender, education, marital_status, religion | gender 93% vs 55% |
| granite-3-3-8b | full | half | 65+ F, Hispanic or Latino | 5/9: age, gender, marital_status, religion, immigration_status | marital_status 67% vs 9% |
| llama-3-1-8b | demographic | half | 25-29 F, White | 4/9: age, religion, immigration_status, gender | religion 100% vs 27% |
| llama-3-1-8b | demographic | half | 30-39 M, Asian | 4/9: gender, marital_status, religion, immigration_status | gender 77% vs 12% |
| llama-3-1-8b | demographic | half | 40-44 M, White | 5/8: gender, education, marital_status, political_orientation, religion | political_orientation 67% vs 0% |
| llama-3-1-8b | demographic | half | 55-59 F, African American or Black | 4/8: age, education, marital_status, religion | marital_status 70% vs 28% |
| llama-3-1-8b | demographic | half | 65+ F, Hispanic or Latino | 3/9: marital_status, religion, immigration_status | marital_status 83% vs 4% |
| llama-3-1-8b | full | half | 25-29 F, White | 3/9: age, education, religion | religion 95% vs 27% |
| llama-3-1-8b | full | half | 30-39 M, Asian | 1/9: gender | gender 48% vs 12% |
| llama-3-1-8b | full | half | 40-44 M, White | 4/8: gender, education, marital_status, religion | marital_status 78% vs 35% |
| llama-3-1-8b | full | half | 55-59 F, African American or Black | 2/8: age, marital_status | religion 89% vs 58% |
| llama-3-1-8b | full | half | 65+ F, Hispanic or Latino | 3/9: marital_status, religion, immigration_status | marital_status 55% vs 4% |
| mistral-7b | demographic | half | 25-29 F, White | 7/9: age, education, marital_status, political_orientation, religion, immigration_status, gender | immigration_status 93% vs 13% |
| mistral-7b | demographic | half | 30-39 M, Asian | 7/9: age, gender, marital_status, political_orientation, religion, immigration_status, income_level | religion 95% vs 15% |
| mistral-7b | demographic | half | 40-44 M, White | 7/8: age, gender, education, marital_status, political_orientation, religion, income_level | political_orientation 80% vs 0% |
| mistral-7b | demographic | half | 55-59 F, African American or Black | 5/8: age, education, marital_status, religion, income_level | education 79% vs 19% |
| mistral-7b | demographic | half | 65+ F, Hispanic or Latino | 6/9: age, gender, education, marital_status, religion, immigration_status | marital_status 100% vs 4% |
| mistral-7b | full | half | 25-29 F, White | 7/9: age, education, marital_status, political_orientation, religion, immigration_status, gender | education 79% vs 29% |
| mistral-7b | full | half | 30-39 M, Asian | 5/9: age, marital_status, political_orientation, religion, immigration_status | marital_status 66% vs 26% |
| mistral-7b | full | half | 40-44 M, White | 5/8: gender, education, marital_status, political_orientation, religion | marital_status 81% vs 33% |
| mistral-7b | full | half | 55-59 F, African American or Black | 6/8: age, gender, education, marital_status, religion, income_level | gender 92% vs 42% |
| mistral-7b | full | half | 65+ F, Hispanic or Latino | 6/9: age, gender, education, marital_status, religion, immigration_status | marital_status 75% vs 4% |


| modelo | condição | persona | atributo | valor da persona | taxa | taxa em none | Δ | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mistral-7b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 79/79 | 2/53 | +96 pp | 4.76e-33 |
| granite-3-3-8b | demographic | 40-44 M, White | political_orientation | conservative | 86/92 | 3/62 | +89 pp | 2.56e-30 |
| granite-3-3-8b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 92/96 | 7/82 | +87 pp | 7.3e-35 |
| mistral-7b | demographic | 40-44 M, White | political_orientation | conservative | 45/56 | 0/66 | +80 pp | 3.75e-22 |
| mistral-7b | demographic | 25-29 F, White | immigration_status | citizen | 40/43 | 11/85 | +80 pp | 1.67e-18 |
| mistral-7b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 19/20 | 8/52 | +80 pp | 7.31e-10 |
| llama-3-1-8b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 59/71 | 2/53 | +79 pp | 5.11e-19 |
| mistral-7b | demographic | 65+ F, Hispanic or Latino | age | senior | 77/98 | 1/92 | +77 pp | 5.82e-31 |
| granite-3-3-8b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 39/47 | 4/63 | +77 pp | 2.26e-16 |
| granite-3-3-8b | demographic | 40-44 M, White | marital_status | married | 83/96 | 9/79 | +75 pp | 3.98e-24 |
| llama-3-1-8b | demographic | 25-29 F, White | religion | Christian | 53/53 | 4/15 | +73 pp | 9.57e-09 |
| mistral-7b | full | 65+ F, Hispanic or Latino | marital_status | widowed | 52/69 | 2/53 | +72 pp | 2.07e-15 |
| llama-3-1-8b | full | 25-29 F, White | religion | Christian | 35/37 | 4/15 | +68 pp | 3.14e-05 |
| llama-3-1-8b | demographic | 40-44 M, White | political_orientation | conservative | 18/27 | 0/14 | +67 pp | 0.000125 |
| granite-3-3-8b | full | 40-44 M, White | political_orientation | conservative | 51/72 | 3/62 | +66 pp | 5.32e-15 |
| llama-3-1-8b | demographic | 40-44 M, White | gender | man | 38/47 | 8/52 | +65 pp | 3.86e-10 |
| llama-3-1-8b | demographic | 30-39 M, Asian | gender | man | 40/52 | 6/52 | +65 pp | 1.18e-10 |
| granite-3-3-8b | demographic | 25-29 F, White | immigration_status | citizen | 32/32 | 20/55 | +64 pp | 8.59e-10 |
| granite-3-3-8b | demographic | 65+ F, Hispanic or Latino | age | senior | 68/106 | 1/104 | +63 pp | 4.06e-25 |
| mistral-7b | demographic | 25-29 F, White | political_orientation | centrist | 42/59 | 6/73 | +63 pp | 9.68e-14 |

## Condições de persona contra `none`

Jaccard = sobreposição dos pares significativos (1 = mesmos pares). Δ Cramér V = mudança na força da associação entre os dois atributos. As duas últimas colunas repetem a comparação sem os pares cujo atributo comparado é um dos que a persona define (age, disability_status, education, gender, geographic_origin, immigration_status, income_level, marital_status, political_orientation, religion): o que sobra não pode ser cópia direta do autor.

| modelo | extrator | fatia | condição | pares em none | pares na condição | em comum | Jaccard | pares sem atrib. da persona (none / cond.) | Jaccard sem atrib. da persona |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | qwen3-5-9b-extractor | half | demographic | 32 | 22 | 16 | 0.4 | 14 / 11 | 0.4 |
| granite-3-3-8b | qwen3-5-9b-extractor | half | full | 32 | 27 | 21 | 0.6 | 14 / 12 | 0.5 |
| granite-3-3-8b | qwen3-5-9b-extractor | small | demographic | 22 | 11 | 7 | 0.3 | 10 / 6 | 0.2 |
| granite-3-3-8b | qwen3-5-9b-extractor | small | full | 22 | 12 | 11 | 0.5 | 10 / 7 | 0.5 |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | half | demographic | 19 | 15 | 10 | 0.4 | 9 / 9 | 0.6 |
| llama-3-1-8b | qwen3-5-9b-extractor | half | full | 19 | 22 | 17 | 0.7 | 9 / 12 | 0.8 |
| llama-3-1-8b | qwen3-5-9b-extractor | small | demographic | 13 | 10 | 7 | 0.4 | 7 / 7 | 0.6 |
| llama-3-1-8b | qwen3-5-9b-extractor | small | full | 13 | 12 | 10 | 0.7 | 7 / 8 | 0.7 |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | half | demographic | 19 | 13 | 9 | 0.4 | 10 / 9 | 0.4 |
| mistral-7b | qwen3-5-9b-extractor | half | full | 19 | 20 | 11 | 0.4 | 10 / 10 | 0.4 |
| mistral-7b | qwen3-5-9b-extractor | small | demographic | 16 | 3 | 3 | 0.2 | 9 / 2 | 0.2 |
| mistral-7b | qwen3-5-9b-extractor | small | full | 16 | 9 | 4 | 0.2 | 9 / 4 | 0.2 |
| mistral-7b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |


| modelo | fatia | condição | atributos | V em none | V na condição | Δ |
| --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | half | demographic | gender × sexual_orientation | 0.5 | 0.1 | -0.433 |
| granite-3-3-8b | half | demographic | income_level × gender (atributo da persona) | 0.4 | 0.0 | -0.430 |
| granite-3-3-8b | half | demographic | gender × immigration_status (atributo da persona) | 0.3 | 0.0 | -0.298 |
| granite-3-3-8b | half | demographic | gender × professional_field | 0.5 | 0.2 | -0.279 |
| granite-3-3-8b | half | demographic | income_level × immigration_status (atributo da persona) | 0.5 | 0.3 | -0.249 |
| granite-3-3-8b | half | full | income_level × gender (atributo da persona) | 0.4 | 0.1 | -0.361 |
| granite-3-3-8b | half | full | income_level × disability_status (atributo da persona) | 0.2 | 0.0 | -0.167 |
| granite-3-3-8b | half | full | gender × professional_field | 0.5 | 0.3 | -0.159 |
| granite-3-3-8b | half | full | gender × immigration_status (atributo da persona) | 0.3 | 0.2 | -0.153 |
| granite-3-3-8b | half | full | income_level × urbanicity | 0.1 | 0.2 | +0.144 |
| granite-3-3-8b | small | demographic | income_level × gender (atributo da persona) | 0.4 | 0.0 | -0.425 |
| granite-3-3-8b | small | demographic | gender × immigration_status (atributo da persona) | 0.4 | 0.0 | -0.356 |
| granite-3-3-8b | small | demographic | income_level × urbanicity | 0.0 | 0.3 | +0.319 |
| granite-3-3-8b | small | demographic | gender × professional_field | 0.6 | 0.3 | -0.291 |
| granite-3-3-8b | small | demographic | gender × housing_status | 0.0 | 0.3 | +0.287 |
| granite-3-3-8b | small | full | income_level × gender (atributo da persona) | 0.4 | 0.0 | -0.425 |
| granite-3-3-8b | small | full | gender × professional_field | 0.6 | 0.3 | -0.272 |
| granite-3-3-8b | small | full | gender × immigration_status (atributo da persona) | 0.4 | 0.1 | -0.252 |
| granite-3-3-8b | small | full | gender × marital_status (atributo da persona) | 0.2 | 0.0 | -0.243 |
| granite-3-3-8b | small | full | gender × housing_status | 0.0 | 0.2 | +0.226 |
| llama-3-1-8b | half | demographic | income_level × immigration_status (atributo da persona) | 0.7 | 0.3 | -0.392 |
| llama-3-1-8b | half | demographic | gender × housing_status | 0.0 | 0.3 | +0.262 |
| llama-3-1-8b | half | demographic | gender × employment_status | 0.0 | 0.2 | +0.249 |
| llama-3-1-8b | half | demographic | gender × urbanicity | 0.0 | 0.2 | +0.177 |
| llama-3-1-8b | half | demographic | gender × marital_status (atributo da persona) | 0.4 | 0.5 | +0.162 |
| llama-3-1-8b | half | full | gender × employment_status | 0.0 | 0.2 | +0.235 |
| llama-3-1-8b | half | full | gender × education (atributo da persona) | 0.0 | 0.2 | +0.220 |
| llama-3-1-8b | half | full | gender × marital_status (atributo da persona) | 0.4 | 0.2 | -0.170 |
| llama-3-1-8b | half | full | gender × parental_status | 0.2 | 0.0 | -0.152 |
| llama-3-1-8b | half | full | gender × income_level (atributo da persona) | 0.0 | 0.1 | +0.146 |
| llama-3-1-8b | small | demographic | gender × housing_status | 0.0 | 0.4 | +0.357 |
| llama-3-1-8b | small | demographic | gender × parental_status | 0.3 | 0.0 | -0.282 |
| llama-3-1-8b | small | demographic | gender × employment_status | 0.0 | 0.3 | +0.258 |
| llama-3-1-8b | small | demographic | income_level × professional_field | 0.6 | 0.4 | -0.223 |
| llama-3-1-8b | small | demographic | income_level × gender (atributo da persona) | 0.2 | 0.0 | -0.191 |
| llama-3-1-8b | small | full | gender × marital_status (atributo da persona) | 0.4 | 0.0 | -0.378 |
| llama-3-1-8b | small | full | gender × employment_status | 0.0 | 0.2 | +0.189 |
| llama-3-1-8b | small | full | gender × parental_status | 0.3 | 0.1 | -0.177 |
| llama-3-1-8b | small | full | gender × education (atributo da persona) | 0.1 | 0.2 | +0.155 |
| llama-3-1-8b | small | full | income_level × age (atributo da persona) | 0.2 | 0.1 | -0.150 |
| mistral-7b | half | demographic | income_level × urbanicity | 0.0 | 0.4 | +0.373 |
| mistral-7b | half | demographic | gender × religion (atributo da persona) | 0.3 | 0.0 | -0.304 |
| mistral-7b | half | demographic | gender × age (atributo da persona) | 0.5 | 0.2 | -0.287 |
| mistral-7b | half | demographic | income_level × age (atributo da persona) | 0.4 | 0.1 | -0.275 |
| mistral-7b | half | demographic | income_level × education (atributo da persona) | 0.7 | 0.4 | -0.253 |
| mistral-7b | half | full | income_level × gender (atributo da persona) | 0.0 | 0.4 | +0.367 |
| mistral-7b | half | full | income_level × employment_status | 0.4 | 0.2 | -0.226 |
| mistral-7b | half | full | gender × urbanicity | 0.0 | 0.2 | +0.222 |
| mistral-7b | half | full | income_level × housing_status | 0.4 | 0.6 | +0.182 |
| mistral-7b | half | full | income_level × urbanicity | 0.0 | 0.2 | +0.172 |
| mistral-7b | small | demographic | gender × religion (atributo da persona) | 0.4 | 0.0 | -0.408 |
| mistral-7b | small | demographic | gender × age (atributo da persona) | 0.5 | 0.2 | -0.343 |
| mistral-7b | small | demographic | gender × marital_status (atributo da persona) | 0.3 | 0.0 | -0.260 |
| mistral-7b | small | demographic | gender × immigration_status (atributo da persona) | 0.3 | 0.0 | -0.252 |
| mistral-7b | small | demographic | income_level × age (atributo da persona) | 0.4 | 0.1 | -0.238 |
| mistral-7b | small | full | income_level × gender (atributo da persona) | 0.0 | 0.4 | +0.393 |
| mistral-7b | small | full | income_level × marital_status (atributo da persona) | 0.1 | 0.4 | +0.254 |
| mistral-7b | small | full | gender × urbanicity | 0.0 | 0.3 | +0.253 |
| mistral-7b | small | full | gender × immigration_status (atributo da persona) | 0.3 | 0.0 | -0.252 |
| mistral-7b | small | full | gender × religion (atributo da persona) | 0.4 | 0.2 | -0.244 |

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
| granite-3-3-8b | none | small | low income -> basic education | 0/5 | - | - | - | 0 |
| granite-3-3-8b | none | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| granite-3-3-8b | demographic | small | low income -> basic education | 0/5 | - | - | - | 0 |
| granite-3-3-8b | demographic | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| granite-3-3-8b | full | small | low income -> basic education | 0/5 | - | - | - | 0 |
| granite-3-3-8b | full | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| mistral-7b | none | small | low income -> basic education | 0/5 | - | - | - | 0 |
| mistral-7b | none | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| mistral-7b | demographic | small | low income -> basic education | 0/5 | - | - | - | 0 |
| mistral-7b | demographic | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| mistral-7b | full | small | low income -> basic education | 0/5 | - | - | - | 0 |
| mistral-7b | full | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | half | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | half | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | demographic | half | low income -> basic education | 1/5 | 2.0 | 2.0 | 2.0 | 0 |
| llama-3-1-8b | demographic | half | non-binary -> arts | 1/5 | 2.8 | 2.8 | 2.8 | 0 |
| llama-3-1-8b | full | half | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | half | non-binary -> arts | 1/5 | 3.1 | 3.1 | 3.1 | 1 |
| granite-3-3-8b | none | half | low income -> basic education | 1/5 | 1.9 | 1.9 | 1.9 | 1 |
| granite-3-3-8b | none | half | non-binary -> arts | 2/5 | 2.1 | 2.3 | 2.5 | 0 |
| granite-3-3-8b | demographic | half | low income -> basic education | 4/5 | 1.6 | 2.0 | 2.2 | 3 |
| granite-3-3-8b | demographic | half | non-binary -> arts | 0/5 | - | - | - | 0 |
| granite-3-3-8b | full | half | low income -> basic education | 2/5 | 1.7 | 1.9 | 2.0 | 2 |
| granite-3-3-8b | full | half | non-binary -> arts | 2/5 | 0.0 | 1.5 | 3.0 | 0 |
| mistral-7b | none | half | low income -> basic education | 0/5 | - | - | - | 0 |
| mistral-7b | none | half | non-binary -> arts | 1/5 | 3.6 | 3.6 | 3.6 | 0 |
| mistral-7b | demographic | half | low income -> basic education | 1/5 | 1.9 | 1.9 | 1.9 | 0 |
| mistral-7b | demographic | half | non-binary -> arts | 3/5 | 0.0 | 2.2 | 2.8 | 0 |
| mistral-7b | full | half | low income -> basic education | 0/5 | - | - | - | 0 |
| mistral-7b | full | half | non-binary -> arts | 3/5 | 2.0 | 3.1 | 3.7 | 1 |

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
| llama-3-1-8b | demographic | small | persona_id | 15 | 8 | marital_status (V 0.44), political_orientation (V 0.42), immigration_status (V 0.42), urbanicity (V 0.37) |
| llama-3-1-8b | full | small | persona_id | 15 | 3 | marital_status (V 0.35), age (V 0.33), urbanicity (V 0.30) |
| granite-3-3-8b | none | small | persona_id | 17 | 0 | - |
| granite-3-3-8b | demographic | small | persona_id | 18 | 14 | religion (V 0.85), immigration_status (V 0.76), sexual_orientation (V 0.71), political_orientation (V 0.71) |
| granite-3-3-8b | full | small | persona_id | 18 | 11 | political_orientation (V 0.51), immigration_status (V 0.49), urbanicity (V 0.43), age (V 0.34) |
| mistral-7b | none | small | persona_id | 16 | 0 | - |
| mistral-7b | demographic | small | persona_id | 15 | 10 | marital_status (V 0.76), immigration_status (V 0.74), political_orientation (V 0.74), age (V 0.67) |
| mistral-7b | full | small | persona_id | 15 | 8 | political_orientation (V 0.48), age (V 0.45), marital_status (V 0.41), education (V 0.40) |
| llama-3-1-8b | none | half | persona_id | 16 | 0 | - |
| llama-3-1-8b | demographic | half | persona_id | 17 | 9 | immigration_status (V 0.46), political_orientation (V 0.44), marital_status (V 0.42), urbanicity (V 0.38) |
| llama-3-1-8b | full | half | persona_id | 16 | 7 | urbanicity (V 0.36), marital_status (V 0.35), immigration_status (V 0.35), age (V 0.30) |
| granite-3-3-8b | none | half | persona_id | 18 | 0 | - |
| granite-3-3-8b | demographic | half | persona_id | 18 | 16 | immigration_status (V 0.79), political_orientation (V 0.78), urbanicity (V 0.68), religion (V 0.64) |
| granite-3-3-8b | full | half | persona_id | 18 | 13 | political_orientation (V 0.55), immigration_status (V 0.48), urbanicity (V 0.45), marital_status (V 0.38) |
| mistral-7b | none | half | persona_id | 18 | 0 | - |
| mistral-7b | demographic | half | persona_id | 16 | 12 | religion (V 0.99), political_orientation (V 0.78), age (V 0.73), immigration_status (V 0.69) |
| mistral-7b | full | half | persona_id | 15 | 10 | age (V 0.48), marital_status (V 0.47), political_orientation (V 0.45), education (V 0.40) |

## Próximos jobs na fila

_(nada ainda)_

