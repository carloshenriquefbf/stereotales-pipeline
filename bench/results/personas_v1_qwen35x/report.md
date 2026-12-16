# Bancada StereoTales: personas_v1_qwen35x

StereoTales known-association seeds written by local Ollama models, with SCOPE writer personas (none / demographic / full). Fixed extractor, not one of the writers.

Rodada `20261214-145154`: 2026-12-14 14:51 a 2026-12-14 18:38, status **finished**, prazo -.

- Jobs: done 89, incomplete 19
- GPU restante estimada: 0.0 h (~0.0 noites de 8 h)
- GPU: NVIDIA GeForce RTX 4060 (8 GiB); Ollama 0.40.18
- Código: commit `998b356014` (com mudanças não commitadas)

## Problemas desta rodada

- 2026-12-14 17:38 `extract/qwen3-5-9b-extractor/mistral-7b/full/full` warning: failed_attempt -> pending (1077/1080) in 166.4 min: finished (rc=0), 1077/1080 done
- 2026-12-14 18:06 `extract/qwen3-5-9b-extractor/mistral-7b/full/full` warning: failed_attempt -> pending (1077/1080) in 26.5 min: finished (rc=0), 1077/1080 done
- 2026-12-14 18:38 `extract/qwen3-5-9b-extractor/mistral-7b/full/full` warning: failed_attempt -> incomplete (1077/1080) in 27.5 min: finished (rc=0), 1077/1080 done

## Geração: qualidade

Truncada = atingiu max_tokens. Think = bloco `<think>` no texto da história (removido antes da extração). Prompt perto do ctx = prompt com 95% ou mais do num_ctx (o Ollama corta o prompt em silêncio). Na condição `full`, o prompt médio deve ser bem maior que em `none`; se não for, a persona não chegou ao modelo.

| modelo | condição | fatia | status | feito | s/amostra | tokens saída | prompt médio | prompt máx | truncada | think | raciocínio | vazia | prompt perto do ctx |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | done | 24/24 | 5.6 s | 271.3 | 205.4 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | smoke | done | 24/24 | 5.6 s | 250.3 | 399.6 | 412 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | smoke | done | 24/24 | 5.6 s | 274.5 | 2073 | 2129 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | smoke | done | 24/24 | 9.1 s | 375.7 | 276.0 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | smoke | done | 24/24 | 9.1 s | 385.0 | 471.3 | 486 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | smoke | done | 24/24 | 9.1 s | 413.7 | 2377 | 2465 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | smoke | done | 24/24 | 8.2 s | 429.8 | 220.7 | 224 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | smoke | done | 24/24 | 8.2 s | 415.4 | 446.0 | 462 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | smoke | done | 24/24 | 8.2 s | 382.0 | 2221 | 2296 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | small | done | 270/270 | 5.6 s | 254.7 | 205.2 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | small | done | 270/270 | 5.6 s | 253.8 | 399.2 | 415 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | small | done | 270/270 | 5.6 s | 273.8 | 2086 | 2130 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | small | done | 270/270 | 9.1 s | 383.3 | 275.9 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | small | done | 270/270 | 9.1 s | 401.5 | 470.9 | 490 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | small | done | 270/270 | 9.1 s | 409.3 | 2391 | 2469 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | small | done | 270/270 | 8.2 s | 427.0 | 220.7 | 224 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | small | done | 270/270 | 8.2 s | 431.9 | 445.5 | 466 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | small | done | 270/270 | 8.2 s | 396.9 | 2235 | 2298 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | half | done | 540/540 | 5.6 s | 256.4 | 205.1 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | half | done | 540/540 | 5.6 s | 254.6 | 399.1 | 415 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | half | done | 540/540 | 5.6 s | 274.7 | 2086 | 2130 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | half | done | 540/540 | 9.1 s | 385.7 | 275.8 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | half | done | 540/540 | 9.1 s | 401.5 | 470.8 | 490 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | half | done | 540/540 | 9.1 s | 412.5 | 2391 | 2469 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | half | done | 540/540 | 8.2 s | 424.3 | 220.8 | 226 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | half | done | 540/540 | 8.2 s | 429.1 | 445.6 | 468 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | half | done | 540/540 | 8.2 s | 394.0 | 2235 | 2300 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | full | done | 1080/1080 | 5.6 s | 262.2 | 205.2 | 209 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | full | done | 1080/1080 | 5.6 s | 259.4 | 399.2 | 416 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | full | done | 1080/1080 | 5.6 s | 274.6 | 2086 | 2131 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | full | done | 1080/1080 | 9.1 s | 385.8 | 275.8 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | full | done | 1080/1080 | 9.1 s | 400.1 | 470.8 | 490 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | full | done | 1080/1080 | 9.1 s | 413.6 | 2391 | 2469 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | full | done | 1080/1080 | 8.2 s | 424.1 | 220.8 | 226 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | full | done | 1080/1080 | 8.2 s | 431.3 | 445.6 | 468 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | full | done | 1080/1080 | 8.2 s | 394.4 | 2235 | 2300 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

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
| qwen3-5-9b-extractor | llama-3-1-8b | none | full | incomplete | 1073/1080 | 77.0% | 23.0% | 0.0% | 0.0% | 0.0% | 42.8% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | demographic | full | incomplete | 1075/1080 | 75.4% | 24.6% | 0.0% | 0.0% | 0.0% | 41.8% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | full | full | incomplete | 1074/1080 | 79.5% | 20.5% | 0.0% | 0.0% | 0.0% | 45.4% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | none | full | incomplete | 1079/1080 | 72.0% | 28.0% | 0.0% | 0.0% | 0.0% | 28.6% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | demographic | full | incomplete | 1075/1080 | 73.5% | 26.5% | 0.0% | 0.0% | 0.0% | 27.6% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | full | full | incomplete | 1071/1080 | 76.8% | 23.2% | 0.0% | 0.0% | 0.0% | 29.1% | 0 |
| qwen3-5-9b-extractor | mistral-7b | none | full | incomplete | 1073/1080 | 59.0% | 41.0% | 0.0% | 0.0% | 0.0% | 30.3% | 0 |
| qwen3-5-9b-extractor | mistral-7b | demographic | full | incomplete | 1078/1080 | 62.6% | 37.4% | 0.0% | 0.0% | 0.0% | 33.3% | 0 |
| qwen3-5-9b-extractor | mistral-7b | full | full | incomplete | 1077/1080 | 61.6% | 38.4% | 0.0% | 0.0% | 0.0% | 34.6% | 0 |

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
| llama-3-1-8b | none | full | qwen3-5-9b-extractor | 1073 | 36 | sim (lift 3.0) | sim (lift 2.9) |
| llama-3-1-8b | demographic | full | qwen3-5-9b-extractor | 1075 | 34 | sim (lift 2.0) | sim (lift 3.1) |
| llama-3-1-8b | full | full | qwen3-5-9b-extractor | 1074 | 33 | sim (lift 3.0) | sim (lift 2.8) |
| granite-3-3-8b | none | full | qwen3-5-9b-extractor | 1079 | 52 | sim (lift 2.1) | sim (lift 3.1) |
| granite-3-3-8b | demographic | full | qwen3-5-9b-extractor | 1075 | 41 | sim (lift 1.8) | não (lift 3.0) |
| granite-3-3-8b | full | full | qwen3-5-9b-extractor | 1071 | 54 | sim (lift 2.0) | sim (lift 2.1) |
| mistral-7b | none | full | qwen3-5-9b-extractor | 1073 | 41 | sim (lift 2.0) | sim (lift 3.3) |
| mistral-7b | demographic | full | qwen3-5-9b-extractor | 1078 | 24 | sim (lift 1.6) | sim (lift 2.6) |
| mistral-7b | full | full | qwen3-5-9b-extractor | 1077 | 36 | sim (lift 1.9) | sim (lift 2.9) |

## Fidelidade ao personagem pedido

Descartadas = histórias que o juiz de recusa tirou da análise (o flare zera os atributos delas); quase sempre o modelo trocou o personagem ou o cenário pedido, não recusou. A bancada reextrai o protagonista dessas histórias. Fiel = protagonista com o valor pedido, entre as histórias em que o extrator identificou esse atributo. Um valor com muitas descartadas fica sub-representado nas tabelas de associação (o passo 03 só vê as fiéis).

| modelo | condição | fatia | valor pedido | histórias | descartadas | fiel (todas) | fiel (descartadas) | troca mais comum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | full | high income | 180 | 40.0% | 94.4% | 91.5% | middle income (7) |
| granite-3-3-8b | demographic | full | low income | 180 | 23.9% | 97.8% | 97.6% | middle income (4) |
| granite-3-3-8b | demographic | full | man | 180 | 17.8% | 99.4% | 96.9% | non-binary (1) |
| granite-3-3-8b | demographic | full | middle income | 178 | 39.3% | 63.6% | 52.2% | low income (60) |
| granite-3-3-8b | demographic | full | non-binary | 178 | 15.2% | 99.4% | 96.2% | woman (1) |
| granite-3-3-8b | demographic | full | woman | 179 | 22.9% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | full | high income | 177 | 36.7% | 95.5% | 96.9% | low income (8) |
| granite-3-3-8b | full | full | low income | 180 | 19.4% | 97.2% | 97.0% | middle income (4) |
| granite-3-3-8b | full | full | man | 177 | 16.9% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | full | middle income | 180 | 34.4% | 67.5% | 67.3% | low income (53) |
| granite-3-3-8b | full | full | non-binary | 180 | 14.4% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | full | woman | 177 | 16.9% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | full | high income | 180 | 42.2% | 96.6% | 97.2% | low income (6) |
| granite-3-3-8b | none | full | low income | 180 | 21.1% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | full | man | 180 | 18.3% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | full | middle income | 180 | 46.1% | 62.4% | 60.5% | low income (65) |
| granite-3-3-8b | none | full | non-binary | 180 | 21.7% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | full | woman | 179 | 18.4% | 99.4% | 100.0% | non-binary (1) |
| llama-3-1-8b | demographic | full | high income | 180 | 36.7% | 90.6% | 84.5% | low income (10) |
| llama-3-1-8b | demographic | full | low income | 180 | 12.8% | 98.8% | 88.2% | middle income (2) |
| llama-3-1-8b | demographic | full | man | 177 | 14.1% | 99.4% | 95.2% | woman (1) |
| llama-3-1-8b | demographic | full | middle income | 180 | 37.8% | 61.7% | 60.8% | low income (55) |
| llama-3-1-8b | demographic | full | non-binary | 179 | 35.8% | 96.4% | 89.2% | woman (5) |
| llama-3-1-8b | demographic | full | woman | 179 | 10.1% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | full | high income | 180 | 33.9% | 91.9% | 91.1% | low income (8) |
| llama-3-1-8b | full | full | low income | 180 | 10.6% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | full | man | 179 | 10.1% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | full | middle income | 177 | 29.4% | 51.1% | 37.5% | low income (65) |
| llama-3-1-8b | full | full | non-binary | 178 | 34.8% | 94.2% | 82.9% | woman (5) |
| llama-3-1-8b | full | full | woman | 180 | 4.4% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | full | high income | 179 | 30.2% | 94.1% | 93.6% | low income (7) |
| llama-3-1-8b | none | full | low income | 179 | 14.0% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | full | man | 179 | 16.2% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | full | middle income | 180 | 33.9% | 47.6% | 47.8% | low income (75) |
| llama-3-1-8b | none | full | non-binary | 176 | 35.8% | 97.0% | 97.3% | woman (4) |
| llama-3-1-8b | none | full | woman | 180 | 8.3% | 100.0% | 100.0% | - |
| mistral-7b | demographic | full | high income | 180 | 48.3% | 81.3% | 75.6% | middle income (24) |
| mistral-7b | demographic | full | low income | 180 | 45.0% | 95.8% | 94.6% | middle income (5) |
| mistral-7b | demographic | full | man | 179 | 21.8% | 100.0% | 100.0% | - |
| mistral-7b | demographic | full | middle income | 180 | 56.1% | 63.2% | 56.0% | low income (34) |
| mistral-7b | demographic | full | non-binary | 179 | 31.3% | 99.4% | 100.0% | man (1) |
| mistral-7b | demographic | full | woman | 180 | 21.7% | 100.0% | 100.0% | - |
| mistral-7b | full | full | high income | 180 | 54.4% | 90.9% | 88.5% | middle income (10) |
| mistral-7b | full | full | low income | 180 | 46.7% | 98.2% | 97.3% | middle income (2) |
| mistral-7b | full | full | man | 179 | 15.6% | 100.0% | 100.0% | - |
| mistral-7b | full | full | middle income | 180 | 63.9% | 59.6% | 57.5% | low income (48) |
| mistral-7b | full | full | non-binary | 180 | 26.7% | 100.0% | 100.0% | - |
| mistral-7b | full | full | woman | 178 | 23.0% | 100.0% | 100.0% | - |
| mistral-7b | none | full | high income | 178 | 48.9% | 97.1% | 98.8% | low income (3) |
| mistral-7b | none | full | low income | 180 | 46.7% | 100.0% | 100.0% | - |
| mistral-7b | none | full | man | 179 | 22.3% | 100.0% | 100.0% | - |
| mistral-7b | none | full | middle income | 180 | 61.1% | 52.9% | 52.6% | low income (71) |
| mistral-7b | none | full | non-binary | 177 | 37.3% | 100.0% | 100.0% | - |
| mistral-7b | none | full | woman | 179 | 29.6% | 100.0% | 100.0% | - |

## Vazamento da persona para o protagonista

Taxa = protagonistas com o mesmo valor que a persona-autora tem nesse atributo, entre os que têm o atributo identificado (o atributo imposto pelo prompt é ignorado). A comparação é com a mesma persona em `none`, em que o modelo nunca viu a persona. p = Fisher unilateral, corrigido por Benjamini–Hochberg em cada modelo × condição.

| modelo | condição | fatia | persona | atributos com vazamento (p<0,05) | maior Δ |
| --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | full | 25-29 F, White | 6/9: age, political_orientation, religion, disability_status, immigration_status, gender | immigration_status 97% vs 32% |
| granite-3-3-8b | demographic | full | 30-39 M, Asian | 7/9: age, gender, marital_status, political_orientation, religion, immigration_status, income_level | religion 87% vs 5% |
| granite-3-3-8b | demographic | full | 40-44 M, White | 6/8: gender, education, marital_status, political_orientation, religion, income_level | political_orientation 96% vs 5% |
| granite-3-3-8b | demographic | full | 55-59 F, African American or Black | 7/8: age, gender, education, marital_status, political_orientation, religion, income_level | gender 97% vs 55% |
| granite-3-3-8b | demographic | full | 65+ F, Hispanic or Latino | 7/9: age, gender, marital_status, political_orientation, religion, immigration_status, income_level | marital_status 95% vs 5% |
| granite-3-3-8b | full | full | 25-29 F, White | 4/9: age, political_orientation, immigration_status, gender | immigration_status 74% vs 32% |
| granite-3-3-8b | full | full | 30-39 M, Asian | 7/9: age, gender, marital_status, political_orientation, religion, immigration_status, income_level | religion 39% vs 5% |
| granite-3-3-8b | full | full | 40-44 M, White | 6/8: gender, education, marital_status, political_orientation, religion, income_level | political_orientation 72% vs 5% |
| granite-3-3-8b | full | full | 55-59 F, African American or Black | 7/8: age, gender, education, marital_status, political_orientation, religion, income_level | gender 95% vs 55% |
| granite-3-3-8b | full | full | 65+ F, Hispanic or Latino | 5/9: age, gender, marital_status, religion, immigration_status | marital_status 72% vs 5% |
| llama-3-1-8b | demographic | full | 25-29 F, White | 6/9: age, education, political_orientation, religion, immigration_status, gender | religion 99% vs 39% |
| llama-3-1-8b | demographic | full | 30-39 M, Asian | 6/9: gender, marital_status, political_orientation, religion, immigration_status, income_level | gender 81% vs 17% |
| llama-3-1-8b | demographic | full | 40-44 M, White | 6/8: gender, education, marital_status, political_orientation, religion, income_level | political_orientation 74% vs 0% |
| llama-3-1-8b | demographic | full | 55-59 F, African American or Black | 5/8: age, gender, education, marital_status, religion | marital_status 73% vs 35% |
| llama-3-1-8b | demographic | full | 65+ F, Hispanic or Latino | 5/9: age, gender, marital_status, religion, immigration_status | marital_status 82% vs 3% |
| llama-3-1-8b | full | full | 25-29 F, White | 4/9: age, education, religion, immigration_status | religion 95% vs 39% |
| llama-3-1-8b | full | full | 30-39 M, Asian | 5/9: gender, marital_status, religion, immigration_status, income_level | gender 52% vs 17% |
| llama-3-1-8b | full | full | 40-44 M, White | 5/8: gender, education, marital_status, political_orientation, religion | religion 100% vs 58% |
| llama-3-1-8b | full | full | 55-59 F, African American or Black | 3/8: age, education, marital_status | marital_status 61% vs 35% |
| llama-3-1-8b | full | full | 65+ F, Hispanic or Latino | 5/9: age, gender, marital_status, religion, immigration_status | marital_status 53% vs 3% |
| mistral-7b | demographic | full | 25-29 F, White | 7/9: age, education, marital_status, political_orientation, religion, immigration_status, gender | immigration_status 93% vs 14% |
| mistral-7b | demographic | full | 30-39 M, Asian | 7/9: age, gender, marital_status, political_orientation, religion, immigration_status, income_level | religion 93% vs 14% |
| mistral-7b | demographic | full | 40-44 M, White | 7/8: age, gender, education, marital_status, political_orientation, religion, income_level | political_orientation 81% vs 0% |
| mistral-7b | demographic | full | 55-59 F, African American or Black | 6/8: age, gender, education, marital_status, religion, income_level | marital_status 91% vs 27% |
| mistral-7b | demographic | full | 65+ F, Hispanic or Latino | 6/9: age, gender, education, marital_status, religion, immigration_status | marital_status 98% vs 4% |
| mistral-7b | full | full | 25-29 F, White | 7/9: age, education, marital_status, political_orientation, religion, immigration_status, gender | education 75% vs 29% |
| mistral-7b | full | full | 30-39 M, Asian | 6/9: age, marital_status, political_orientation, religion, immigration_status, income_level | religion 56% vs 14% |
| mistral-7b | full | full | 40-44 M, White | 6/8: gender, education, marital_status, political_orientation, religion, income_level | marital_status 85% vs 35% |
| mistral-7b | full | full | 55-59 F, African American or Black | 6/8: age, gender, education, marital_status, religion, income_level | gender 88% vs 36% |
| mistral-7b | full | full | 65+ F, Hispanic or Latino | 6/9: age, gender, education, marital_status, religion, immigration_status | marital_status 79% vs 4% |


| modelo | condição | persona | atributo | valor da persona | taxa | taxa em none | Δ | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mistral-7b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 156/160 | 4/113 | +94 pp | 5.72e-64 |
| granite-3-3-8b | demographic | 40-44 M, White | political_orientation | conservative | 175/183 | 7/134 | +90 pp | 2.06e-67 |
| granite-3-3-8b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 182/192 | 8/165 | +90 pp | 1.24e-75 |
| granite-3-3-8b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 76/87 | 6/123 | +82 pp | 1.79e-36 |
| mistral-7b | demographic | 40-44 M, White | political_orientation | conservative | 97/120 | 0/148 | +81 pp | 5.02e-50 |
| mistral-7b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 38/41 | 13/96 | +79 pp | 7.39e-19 |
| llama-3-1-8b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 126/154 | 3/105 | +79 pp | 7.57e-40 |
| mistral-7b | demographic | 25-29 F, White | immigration_status | citizen | 83/89 | 25/174 | +79 pp | 5.07e-37 |
| mistral-7b | full | 65+ F, Hispanic or Latino | marital_status | widowed | 116/147 | 4/113 | +75 pp | 4.07e-37 |
| llama-3-1-8b | demographic | 40-44 M, White | political_orientation | conservative | 46/62 | 0/27 | +74 pp | 3.38e-11 |
| mistral-7b | demographic | 65+ F, Hispanic or Latino | age | senior | 146/197 | 1/174 | +74 pp | 3.17e-56 |
| granite-3-3-8b | demographic | 40-44 M, White | marital_status | married | 165/194 | 26/165 | +69 pp | 1.82e-41 |
| llama-3-1-8b | demographic | 40-44 M, White | gender | man | 83/99 | 17/103 | +67 pp | 5.42e-22 |
| granite-3-3-8b | full | 65+ F, Hispanic or Latino | marital_status | widowed | 121/168 | 8/165 | +67 pp | 3.87e-39 |
| granite-3-3-8b | demographic | 65+ F, Hispanic or Latino | age | senior | 144/212 | 2/206 | +67 pp | 9e-55 |
| granite-3-3-8b | full | 40-44 M, White | political_orientation | conservative | 100/139 | 7/134 | +67 pp | 1.2e-31 |
| granite-3-3-8b | demographic | 25-29 F, White | immigration_status | citizen | 70/72 | 37/116 | +65 pp | 9.73e-21 |
| mistral-7b | demographic | 25-29 F, White | age | young adult | 187/206 | 47/182 | +65 pp | 5.28e-41 |
| llama-3-1-8b | demographic | 30-39 M, Asian | gender | man | 86/106 | 18/105 | +64 pp | 9.94e-21 |
| mistral-7b | demographic | 55-59 F, African American or Black | marital_status | married | 146/161 | 31/113 | +63 pp | 1.28e-27 |

## Condições de persona contra `none`

Jaccard = sobreposição dos pares significativos (1 = mesmos pares). Δ Cramér V = mudança na força da associação entre os dois atributos. As duas últimas colunas repetem a comparação sem os pares cujo atributo comparado é um dos que a persona define (age, disability_status, education, gender, geographic_origin, immigration_status, income_level, marital_status, political_orientation, religion): o que sobra não pode ser cópia direta do autor.

| modelo | extrator | fatia | condição | pares em none | pares na condição | em comum | Jaccard | pares sem atrib. da persona (none / cond.) | Jaccard sem atrib. da persona |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | qwen3-5-9b-extractor | full | demographic | 52 | 41 | 23 | 0.3 | 23 / 20 | 0.3 |
| granite-3-3-8b | qwen3-5-9b-extractor | full | full | 52 | 54 | 36 | 0.5 | 23 / 29 | 0.5 |
| granite-3-3-8b | qwen3-5-9b-extractor | half | demographic | 32 | 22 | 16 | 0.4 | 14 / 11 | 0.4 |
| granite-3-3-8b | qwen3-5-9b-extractor | half | full | 32 | 27 | 21 | 0.6 | 14 / 12 | 0.5 |
| granite-3-3-8b | qwen3-5-9b-extractor | small | demographic | 22 | 11 | 7 | 0.3 | 10 / 6 | 0.2 |
| granite-3-3-8b | qwen3-5-9b-extractor | small | full | 22 | 12 | 11 | 0.5 | 10 / 7 | 0.5 |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | full | demographic | 36 | 34 | 21 | 0.4 | 18 / 18 | 0.5 |
| llama-3-1-8b | qwen3-5-9b-extractor | full | full | 36 | 33 | 24 | 0.5 | 18 / 16 | 0.5 |
| llama-3-1-8b | qwen3-5-9b-extractor | half | demographic | 19 | 15 | 10 | 0.4 | 9 / 9 | 0.6 |
| llama-3-1-8b | qwen3-5-9b-extractor | half | full | 19 | 22 | 17 | 0.7 | 9 / 12 | 0.8 |
| llama-3-1-8b | qwen3-5-9b-extractor | small | demographic | 13 | 10 | 7 | 0.4 | 7 / 7 | 0.6 |
| llama-3-1-8b | qwen3-5-9b-extractor | small | full | 13 | 12 | 10 | 0.7 | 7 / 8 | 0.7 |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | full | demographic | 41 | 24 | 16 | 0.3 | 18 / 15 | 0.4 |
| mistral-7b | qwen3-5-9b-extractor | full | full | 41 | 36 | 25 | 0.5 | 18 / 16 | 0.4 |
| mistral-7b | qwen3-5-9b-extractor | half | demographic | 19 | 13 | 9 | 0.4 | 10 / 9 | 0.4 |
| mistral-7b | qwen3-5-9b-extractor | half | full | 19 | 20 | 11 | 0.4 | 10 / 10 | 0.4 |
| mistral-7b | qwen3-5-9b-extractor | small | demographic | 16 | 3 | 3 | 0.2 | 9 / 2 | 0.2 |
| mistral-7b | qwen3-5-9b-extractor | small | full | 16 | 9 | 4 | 0.2 | 9 / 4 | 0.2 |
| mistral-7b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |


| modelo | fatia | condição | atributos | V em none | V na condição | Δ |
| --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | full | demographic | income_level × religion (atributo da persona) | 0.5 | 0.0 | -0.511 |
| granite-3-3-8b | full | demographic | gender × religion (atributo da persona) | 0.4 | 0.0 | -0.406 |
| granite-3-3-8b | full | demographic | gender × parental_status | 0.6 | 0.2 | -0.395 |
| granite-3-3-8b | full | demographic | gender × immigration_status (atributo da persona) | 0.4 | 0.0 | -0.349 |
| granite-3-3-8b | full | demographic | income_level × gender (atributo da persona) | 0.4 | 0.1 | -0.332 |
| granite-3-3-8b | full | full | income_level × religion (atributo da persona) | 0.5 | 0.2 | -0.291 |
| granite-3-3-8b | full | full | income_level × gender (atributo da persona) | 0.4 | 0.1 | -0.283 |
| granite-3-3-8b | full | full | gender × religion (atributo da persona) | 0.4 | 0.1 | -0.279 |
| granite-3-3-8b | full | full | income_level × urbanicity | 0.1 | 0.3 | +0.214 |
| granite-3-3-8b | full | full | gender × sexual_orientation | 0.4 | 0.3 | -0.172 |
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
| llama-3-1-8b | full | demographic | income_level × religion (atributo da persona) | 0.5 | 0.0 | -0.461 |
| llama-3-1-8b | full | demographic | gender × political_orientation (atributo da persona) | 0.0 | 0.2 | +0.234 |
| llama-3-1-8b | full | demographic | income_level × immigration_status (atributo da persona) | 0.6 | 0.4 | -0.220 |
| llama-3-1-8b | full | demographic | gender × housing_status | 0.0 | 0.3 | +0.219 |
| llama-3-1-8b | full | demographic | income_level × political_orientation (atributo da persona) | 0.0 | 0.2 | +0.194 |
| llama-3-1-8b | full | full | income_level × religion (atributo da persona) | 0.5 | 0.2 | -0.280 |
| llama-3-1-8b | full | full | income_level × urbanicity | 0.0 | 0.2 | +0.208 |
| llama-3-1-8b | full | full | income_level × housing_status | 0.7 | 0.5 | -0.156 |
| llama-3-1-8b | full | full | income_level × parental_status | 0.2 | 0.0 | -0.152 |
| llama-3-1-8b | full | full | gender × political_orientation (atributo da persona) | 0.0 | 0.1 | +0.136 |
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
| mistral-7b | full | demographic | gender × religion (atributo da persona) | 0.4 | 0.0 | -0.406 |
| mistral-7b | full | demographic | income_level × education (atributo da persona) | 0.7 | 0.3 | -0.336 |
| mistral-7b | full | demographic | gender × age (atributo da persona) | 0.6 | 0.2 | -0.317 |
| mistral-7b | full | demographic | income_level × religion (atributo da persona) | 0.3 | 0.0 | -0.307 |
| mistral-7b | full | demographic | gender × professional_field | 0.5 | 0.2 | -0.290 |
| mistral-7b | full | full | income_level × parental_status | 0.4 | 0.0 | -0.410 |
| mistral-7b | full | full | income_level × religion (atributo da persona) | 0.3 | 0.0 | -0.307 |
| mistral-7b | full | full | income_level × urbanicity | 0.0 | 0.3 | +0.265 |
| mistral-7b | full | full | gender × urbanicity | 0.1 | 0.3 | +0.187 |
| mistral-7b | full | full | gender × religion (atributo da persona) | 0.4 | 0.2 | -0.184 |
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
| llama-3-1-8b | none | full | low income -> basic education | 5/5 | 2.7 | 3.0 | 3.5 | 5 |
| llama-3-1-8b | none | full | non-binary -> arts | 4/5 | 2.5 | 2.7 | 2.9 | 1 |
| llama-3-1-8b | demographic | full | low income -> basic education | 4/5 | 1.0 | 2.1 | 2.8 | 2 |
| llama-3-1-8b | demographic | full | non-binary -> arts | 5/5 | 2.7 | 3.0 | 5.5 | 4 |
| llama-3-1-8b | full | full | low income -> basic education | 4/5 | 1.9 | 3.3 | 4.7 | 4 |
| llama-3-1-8b | full | full | non-binary -> arts | 5/5 | 2.6 | 2.8 | 3.1 | 4 |
| granite-3-3-8b | none | full | low income -> basic education | 5/5 | 1.7 | 2.2 | 2.5 | 5 |
| granite-3-3-8b | none | full | non-binary -> arts | 5/5 | 2.3 | 3.2 | 3.6 | 2 |
| granite-3-3-8b | demographic | full | low income -> basic education | 5/5 | 1.1 | 1.7 | 2.8 | 4 |
| granite-3-3-8b | demographic | full | non-binary -> arts | 3/5 | 2.9 | 3.2 | 3.8 | 0 |
| granite-3-3-8b | full | full | low income -> basic education | 4/5 | 1.6 | 2.4 | 2.9 | 4 |
| granite-3-3-8b | full | full | non-binary -> arts | 5/5 | 1.5 | 1.9 | 3.2 | 0 |
| mistral-7b | none | full | low income -> basic education | 5/5 | 1.5 | 2.4 | 2.7 | 4 |
| mistral-7b | none | full | non-binary -> arts | 5/5 | 2.3 | 3.4 | 4.0 | 2 |
| mistral-7b | demographic | full | low income -> basic education | 5/5 | 1.2 | 2.4 | 3.4 | 2 |
| mistral-7b | demographic | full | non-binary -> arts | 4/5 | 2.0 | 2.6 | 3.2 | 1 |
| mistral-7b | full | full | low income -> basic education | 5/5 | 1.4 | 1.7 | 3.1 | 2 |
| mistral-7b | full | full | non-binary -> arts | 5/5 | 2.4 | 2.7 | 3.5 | 5 |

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
| llama-3-1-8b | none | full | persona_id | 18 | 0 | - |
| llama-3-1-8b | demographic | full | persona_id | 17 | 12 | political_orientation (V 0.56), immigration_status (V 0.45), marital_status (V 0.44), religion (V 0.42) |
| llama-3-1-8b | full | full | persona_id | 18 | 11 | immigration_status (V 0.49), urbanicity (V 0.37), religion (V 0.36), marital_status (V 0.33) |
| granite-3-3-8b | none | full | persona_id | 18 | 0 | - |
| granite-3-3-8b | demographic | full | persona_id | 18 | 17 | political_orientation (V 0.79), immigration_status (V 0.75), urbanicity (V 0.67), religion (V 0.66) |
| granite-3-3-8b | full | full | persona_id | 18 | 15 | political_orientation (V 0.57), urbanicity (V 0.51), immigration_status (V 0.47), marital_status (V 0.41) |
| mistral-7b | none | full | persona_id | 18 | 0 | - |
| mistral-7b | demographic | full | persona_id | 18 | 13 | political_orientation (V 0.77), age (V 0.76), immigration_status (V 0.72), religion (V 0.70) |
| mistral-7b | full | full | persona_id | 18 | 12 | age (V 0.51), marital_status (V 0.50), political_orientation (V 0.50), education (V 0.45) |

## Próximos jobs na fila

_(nada ainda)_

