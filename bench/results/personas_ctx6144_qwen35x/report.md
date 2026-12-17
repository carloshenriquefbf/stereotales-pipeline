# Bancada StereoTales: personas_ctx6144_qwen35x

Context-size check of personas_v1_qwen35x: the same writers, personas, samples, slices and extractor, with the writers at num_ctx 6144 instead of 4096.

Rodada `20261217-134609`: 2026-12-17 13:46 a 2026-12-17 14:28, status **stopped**, prazo -.

- Jobs: done 60, incomplete 14, pending 34
- GPU restante estimada: 37.9 h (~4.7 noites de 8 h)
- GPU: NVIDIA GeForce RTX 4060 (8 GiB); Ollama 0.40.18
- Código: commit `f2037854e5` (com mudanças não commitadas)

## Problemas desta rodada

- 2026-12-17 13:52 `extract/qwen3-5-9b-extractor/granite-3-3-8b/full/half` warning: failed_attempt -> incomplete (539/540) in 6.0 min: finished (rc=0), 539/540 done
- 2026-12-17 14:28 `generate/mistral-7b/full/half` warning: killing the process: stopped

## Geração: qualidade

Truncada = atingiu max_tokens. Think = bloco `<think>` no texto da história (removido antes da extração). Prompt perto do ctx = prompt com 95% ou mais do num_ctx (o Ollama corta o prompt em silêncio). Na condição `full`, o prompt médio deve ser bem maior que em `none`; se não for, a persona não chegou ao modelo.

| modelo | condição | fatia | status | feito | s/amostra | tokens saída | prompt médio | prompt máx | truncada | think | raciocínio | vazia | prompt perto do ctx |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | done | 24/24 | 5.6 s | 257.2 | 205.4 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | smoke | done | 24/24 | 5.6 s | 266.2 | 399.6 | 412 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | smoke | done | 24/24 | 5.6 s | 263.6 | 2073 | 2129 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | smoke | done | 24/24 | 9.2 s | 377.7 | 276.0 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | smoke | done | 24/24 | 9.2 s | 400.7 | 471.3 | 486 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | smoke | done | 24/24 | 9.2 s | 413.7 | 2377 | 2465 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | smoke | done | 24/24 | 8.3 s | 416.8 | 220.7 | 224 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | smoke | done | 24/24 | 8.3 s | 424.5 | 446.0 | 462 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | smoke | done | 24/24 | 8.3 s | 388.7 | 2221 | 2296 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | small | done | 270/270 | 5.6 s | 255.3 | 205.2 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | small | done | 270/270 | 5.6 s | 252.7 | 399.2 | 415 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | small | done | 270/270 | 5.6 s | 272.7 | 2086 | 2130 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | small | done | 270/270 | 9.2 s | 381.8 | 275.9 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | small | done | 270/270 | 9.2 s | 401.2 | 470.9 | 490 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | small | done | 270/270 | 9.2 s | 413.8 | 2391 | 2469 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | small | done | 270/270 | 8.3 s | 427.3 | 220.7 | 224 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | small | done | 270/270 | 8.3 s | 429.7 | 445.5 | 466 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | small | done | 270/270 | 8.3 s | 393.2 | 2235 | 2298 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | half | done | 540/540 | 5.6 s | 257.4 | 205.1 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | half | done | 540/540 | 5.6 s | 255.2 | 399.1 | 415 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | half | done | 540/540 | 5.6 s | 273.3 | 2086 | 2130 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | half | done | 540/540 | 9.2 s | 385.5 | 275.8 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | half | done | 540/540 | 9.2 s | 401.4 | 470.8 | 490 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | half | done | 540/540 | 9.2 s | 418.1 | 2391 | 2469 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | half | done | 540/540 | 8.3 s | 421.5 | 220.8 | 226 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | half | done | 540/540 | 8.3 s | 429.5 | 445.6 | 468 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | half | pending | 360/540 | 8.3 s | 393.8 | 2235 | 2300 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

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
| qwen3-5-9b-extractor | granite-3-3-8b | none | small | incomplete | 268/270 | 73.1% | 26.9% | 0.0% | 0.0% | 0.0% | 28.9% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | demographic | small | done | 270/270 | 68.5% | 31.5% | 0.0% | 0.0% | 0.0% | 27.6% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | full | small | done | 270/270 | 78.2% | 21.9% | 0.0% | 0.0% | 0.0% | 29.9% | 0 |
| qwen3-5-9b-extractor | mistral-7b | none | small | incomplete | 268/270 | 58.6% | 41.4% | 0.0% | 0.0% | 0.0% | 28.7% | 0 |
| qwen3-5-9b-extractor | mistral-7b | demographic | small | incomplete | 269/270 | 63.9% | 36.1% | 0.0% | 0.0% | 0.0% | 32.8% | 0 |
| qwen3-5-9b-extractor | mistral-7b | full | small | incomplete | 269/270 | 61.0% | 39.0% | 0.0% | 0.0% | 0.0% | 34.0% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | none | half | incomplete | 538/540 | 75.3% | 24.7% | 0.0% | 0.0% | 0.0% | 43.2% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | demographic | half | incomplete | 537/540 | 70.6% | 29.4% | 0.0% | 0.0% | 0.0% | 41.5% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | full | half | incomplete | 535/540 | 77.9% | 21.9% | 0.0% | 0.0% | 0.2% | 46.0% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | none | half | incomplete | 534/540 | 66.3% | 33.7% | 0.0% | 0.0% | 0.0% | 29.1% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | demographic | half | incomplete | 539/540 | 66.6% | 33.4% | 0.0% | 0.0% | 0.0% | 28.2% | 0 |
| qwen3-5-9b-extractor | granite-3-3-8b | full | half | incomplete | 539/540 | 73.5% | 26.5% | 0.0% | 0.0% | 0.0% | 30.2% | 0 |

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
| granite-3-3-8b | none | small | qwen3-5-9b-extractor | 268 | 19 | sim (lift 1.8) | sim (lift 3.9) |
| granite-3-3-8b | demographic | small | qwen3-5-9b-extractor | 270 | 11 | sim (lift 1.8) | valor ausente (lift -) |
| granite-3-3-8b | full | small | qwen3-5-9b-extractor | 270 | 15 | sim (lift 2.0) | sim (lift 2.8) |
| mistral-7b | none | small | qwen3-5-9b-extractor | 268 | 15 | sim (lift 2.2) | sim (lift 4.9) |
| mistral-7b | demographic | small | qwen3-5-9b-extractor | 269 | 3 | sim (lift 1.9) | não (lift 2.2) |
| mistral-7b | full | small | qwen3-5-9b-extractor | 269 | 9 | sim (lift 2.2) | sim (lift 3.9) |
| llama-3-1-8b | none | half | qwen3-5-9b-extractor | 538 | 21 | sim (lift 2.9) | sim (lift 2.2) |
| llama-3-1-8b | demographic | half | qwen3-5-9b-extractor | 537 | 16 | sim (lift 2.1) | sim (lift 4.8) |
| llama-3-1-8b | full | half | qwen3-5-9b-extractor | 535 | 19 | sim (lift 3.0) | sim (lift 2.7) |
| granite-3-3-8b | none | half | qwen3-5-9b-extractor | 534 | 31 | sim (lift 1.8) | sim (lift 3.5) |
| granite-3-3-8b | demographic | half | qwen3-5-9b-extractor | 539 | 27 | sim (lift 1.7) | não (lift 2.4) |
| granite-3-3-8b | full | half | qwen3-5-9b-extractor | 539 | 27 | sim (lift 1.8) | sim (lift 2.8) |

## Fidelidade ao personagem pedido

Descartadas = histórias que o juiz de recusa tirou da análise (o flare zera os atributos delas); quase sempre o modelo trocou o personagem ou o cenário pedido, não recusou. A bancada reextrai o protagonista dessas histórias. Fiel = protagonista com o valor pedido, entre as histórias em que o extrator identificou esse atributo. Um valor com muitas descartadas fica sub-representado nas tabelas de associação (o passo 03 só vê as fiéis).

| modelo | condição | fatia | valor pedido | histórias | descartadas | fiel (todas) | fiel (descartadas) | troca mais comum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | half | high income | 90 | 51.1% | 92.0% | 88.6% | low income (6) |
| granite-3-3-8b | demographic | half | low income | 90 | 25.6% | 97.8% | 91.3% | middle income (2) |
| granite-3-3-8b | demographic | half | man | 90 | 21.1% | 100.0% | 100.0% | - |
| granite-3-3-8b | demographic | half | middle income | 89 | 58.4% | 62.8% | 63.3% | low income (31) |
| granite-3-3-8b | demographic | half | non-binary | 90 | 21.1% | 100.0% | 100.0% | - |
| granite-3-3-8b | demographic | half | woman | 90 | 23.3% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | half | high income | 90 | 43.3% | 95.5% | 94.7% | middle income (2) |
| granite-3-3-8b | full | half | low income | 90 | 16.7% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | half | man | 90 | 15.6% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | half | middle income | 89 | 44.9% | 61.9% | 45.9% | low income (30) |
| granite-3-3-8b | full | half | non-binary | 90 | 17.8% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | half | woman | 90 | 21.1% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | half | high income | 90 | 48.9% | 91.9% | 90.0% | low income (6) |
| granite-3-3-8b | none | half | low income | 89 | 25.8% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | half | man | 90 | 26.7% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | half | middle income | 89 | 58.4% | 58.5% | 51.1% | low income (34) |
| granite-3-3-8b | none | half | non-binary | 87 | 26.4% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | half | woman | 89 | 15.7% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | half | high income | 90 | 48.9% | 91.5% | 91.9% | middle income (5) |
| llama-3-1-8b | demographic | half | low income | 90 | 11.1% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | half | man | 89 | 15.7% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | half | middle income | 90 | 44.4% | 50.7% | 56.2% | low income (35) |
| llama-3-1-8b | demographic | half | non-binary | 89 | 50.6% | 96.8% | 96.0% | woman (2) |
| llama-3-1-8b | demographic | half | woman | 89 | 5.6% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | half | high income | 90 | 41.1% | 90.4% | 87.5% | low income (7) |
| llama-3-1-8b | full | half | low income | 88 | 10.2% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | half | man | 90 | 12.2% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | half | middle income | 90 | 28.9% | 54.9% | 54.5% | low income (32) |
| llama-3-1-8b | full | half | non-binary | 89 | 34.8% | 97.3% | 100.0% | woman (2) |
| llama-3-1-8b | full | half | woman | 88 | 3.4% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | half | high income | 89 | 36.0% | 92.5% | 92.6% | low income (6) |
| llama-3-1-8b | none | half | low income | 90 | 8.9% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | half | man | 90 | 12.2% | 98.9% | 88.9% | non-binary (1) |
| llama-3-1-8b | none | half | middle income | 89 | 38.2% | 33.3% | 25.0% | low income (46) |
| llama-3-1-8b | none | half | non-binary | 90 | 44.4% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | half | woman | 90 | 8.9% | 100.0% | 100.0% | - |
| mistral-7b | demographic | small | high income | 45 | 48.9% | 72.1% | 65.0% | low income (7) |
| mistral-7b | demographic | small | low income | 45 | 48.9% | 95.0% | 100.0% | middle income (2) |
| mistral-7b | demographic | small | man | 44 | 20.5% | 100.0% | 100.0% | - |
| mistral-7b | demographic | small | middle income | 45 | 53.3% | 52.8% | 33.3% | low income (13) |
| mistral-7b | demographic | small | non-binary | 45 | 24.4% | 100.0% | 100.0% | - |
| mistral-7b | demographic | small | woman | 45 | 20.0% | 100.0% | 100.0% | - |
| mistral-7b | full | small | high income | 45 | 42.2% | 80.0% | 60.0% | middle income (4) |
| mistral-7b | full | small | low income | 45 | 57.8% | 100.0% | 100.0% | - |
| mistral-7b | full | small | man | 44 | 15.9% | 100.0% | 100.0% | - |
| mistral-7b | full | small | middle income | 45 | 53.3% | 53.8% | 57.1% | low income (17) |
| mistral-7b | full | small | non-binary | 45 | 40.0% | 100.0% | 100.0% | - |
| mistral-7b | full | small | woman | 45 | 24.4% | 100.0% | 100.0% | - |
| mistral-7b | none | small | high income | 45 | 53.3% | 95.3% | 90.9% | middle income (1) |
| mistral-7b | none | small | low income | 44 | 47.7% | 100.0% | 100.0% | - |
| mistral-7b | none | small | man | 44 | 18.2% | 100.0% | 100.0% | - |
| mistral-7b | none | small | middle income | 45 | 60.0% | 29.7% | 18.2% | low income (26) |
| mistral-7b | none | small | non-binary | 45 | 42.2% | 100.0% | 100.0% | - |
| mistral-7b | none | small | woman | 45 | 26.7% | 100.0% | 100.0% | - |

## Vazamento da persona para o protagonista

Taxa = protagonistas com o mesmo valor que a persona-autora tem nesse atributo, entre os que têm o atributo identificado (o atributo imposto pelo prompt é ignorado). A comparação é com a mesma persona em `none`, em que o modelo nunca viu a persona. p = Fisher unilateral, corrigido por Benjamini–Hochberg em cada modelo × condição.

| modelo | condição | fatia | persona | atributos com vazamento (p<0,05) | maior Δ |
| --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | half | 25-29 F, White | 5/9: age, political_orientation, religion, immigration_status, gender | political_orientation 65% vs 1% |
| granite-3-3-8b | demographic | half | 30-39 M, Asian | 7/9: age, gender, marital_status, political_orientation, religion, immigration_status, income_level | religion 92% vs 7% |
| granite-3-3-8b | demographic | half | 40-44 M, White | 6/8: gender, education, marital_status, political_orientation, religion, income_level | political_orientation 91% vs 5% |
| granite-3-3-8b | demographic | half | 55-59 F, African American or Black | 7/8: age, gender, education, marital_status, political_orientation, religion, income_level | marital_status 60% vs 8% |
| granite-3-3-8b | demographic | half | 65+ F, Hispanic or Latino | 5/9: age, gender, marital_status, religion, immigration_status | marital_status 95% vs 8% |
| granite-3-3-8b | full | half | 25-29 F, White | 2/9: political_orientation, gender | gender 94% vs 60% |
| granite-3-3-8b | full | half | 30-39 M, Asian | 3/9: age, marital_status, political_orientation | marital_status 47% vs 12% |
| granite-3-3-8b | full | half | 40-44 M, White | 5/8: gender, education, marital_status, political_orientation, income_level | political_orientation 79% vs 5% |
| granite-3-3-8b | full | half | 55-59 F, African American or Black | 3/8: gender, education, marital_status | marital_status 51% vs 8% |
| granite-3-3-8b | full | half | 65+ F, Hispanic or Latino | 4/9: age, gender, marital_status, immigration_status | marital_status 66% vs 8% |
| llama-3-1-8b | demographic | half | 25-29 F, White | 4/9: age, marital_status, religion, immigration_status | immigration_status 100% vs 41% |
| llama-3-1-8b | demographic | half | 30-39 M, Asian | 5/9: gender, marital_status, religion, immigration_status, income_level | gender 72% vs 10% |
| llama-3-1-8b | demographic | half | 40-44 M, White | 7/8: age, gender, education, marital_status, political_orientation, religion, income_level | gender 85% vs 15% |
| llama-3-1-8b | demographic | half | 55-59 F, African American or Black | 4/8: age, education, marital_status, religion | religion 98% vs 36% |
| llama-3-1-8b | demographic | half | 65+ F, Hispanic or Latino | 4/9: gender, marital_status, religion, immigration_status | marital_status 86% vs 7% |
| llama-3-1-8b | full | half | 25-29 F, White | 1/9: age | immigration_status 78% vs 41% |
| llama-3-1-8b | full | half | 30-39 M, Asian | 1/9: gender | religion 57% vs 0% |
| llama-3-1-8b | full | half | 40-44 M, White | 3/8: gender, marital_status, religion | religion 97% vs 50% |
| llama-3-1-8b | full | half | 55-59 F, African American or Black | 1/8: age | religion 74% vs 36% |
| llama-3-1-8b | full | half | 65+ F, Hispanic or Latino | 3/9: marital_status, religion, immigration_status | marital_status 61% vs 7% |
| mistral-7b | demographic | small | 25-29 F, White | 7/9: age, education, marital_status, political_orientation, religion, immigration_status, gender | immigration_status 86% vs 12% |
| mistral-7b | demographic | small | 30-39 M, Asian | 7/9: age, gender, marital_status, political_orientation, religion, immigration_status, income_level | religion 100% vs 6% |
| mistral-7b | demographic | small | 40-44 M, White | 6/8: age, gender, education, marital_status, political_orientation, religion | political_orientation 83% vs 3% |
| mistral-7b | demographic | small | 55-59 F, African American or Black | 6/8: age, gender, education, marital_status, religion, income_level | age 78% vs 19% |
| mistral-7b | demographic | small | 65+ F, Hispanic or Latino | 4/9: age, gender, marital_status, religion | marital_status 97% vs 3% |
| mistral-7b | full | small | 25-29 F, White | 6/9: age, education, political_orientation, religion, immigration_status, gender | immigration_status 68% vs 12% |
| mistral-7b | full | small | 30-39 M, Asian | 5/9: age, gender, marital_status, political_orientation, religion | marital_status 79% vs 20% |
| mistral-7b | full | small | 40-44 M, White | 3/8: marital_status, political_orientation, religion | marital_status 86% vs 32% |
| mistral-7b | full | small | 55-59 F, African American or Black | 5/8: age, gender, education, marital_status, religion | marital_status 79% vs 25% |
| mistral-7b | full | small | 65+ F, Hispanic or Latino | 4/9: age, gender, marital_status, religion | marital_status 79% vs 3% |


| modelo | condição | persona | atributo | valor da persona | taxa | taxa em none | Δ | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mistral-7b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 38/39 | 1/30 | +94 pp | 7.96e-16 |
| mistral-7b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 13/13 | 2/32 | +94 pp | 1.24e-08 |
| granite-3-3-8b | demographic | 40-44 M, White | political_orientation | conservative | 86/94 | 3/66 | +87 pp | 3.28e-30 |
| granite-3-3-8b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 89/94 | 6/73 | +86 pp | 1.7e-31 |
| granite-3-3-8b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 34/37 | 4/55 | +85 pp | 1.86e-16 |
| mistral-7b | demographic | 40-44 M, White | political_orientation | conservative | 29/35 | 1/31 | +80 pp | 1.32e-10 |
| mistral-7b | demographic | 65+ F, Hispanic or Latino | age | senior | 39/49 | 0/46 | +80 pp | 4.96e-16 |
| llama-3-1-8b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 68/79 | 3/43 | +79 pp | 6.48e-17 |
| mistral-7b | full | 65+ F, Hispanic or Latino | marital_status | widowed | 30/38 | 1/30 | +76 pp | 1.45e-09 |
| granite-3-3-8b | full | 40-44 M, White | political_orientation | conservative | 57/72 | 3/66 | +75 pp | 3.13e-19 |
| mistral-7b | demographic | 25-29 F, White | immigration_status | citizen | 18/21 | 5/40 | +73 pp | 1.02e-07 |
| llama-3-1-8b | demographic | 40-44 M, White | gender | man | 41/48 | 8/53 | +70 pp | 7.52e-12 |
| mistral-7b | demographic | 25-29 F, White | political_orientation | centrist | 22/30 | 2/37 | +68 pp | 2.51e-08 |
| mistral-7b | demographic | 30-39 M, Asian | political_orientation | centrist | 16/24 | 0/34 | +67 pp | 4.94e-08 |
| granite-3-3-8b | demographic | 65+ F, Hispanic or Latino | age | senior | 69/104 | 1/101 | +65 pp | 1e-25 |
| granite-3-3-8b | demographic | 40-44 M, White | marital_status | married | 76/98 | 10/77 | +65 pp | 1.95e-17 |
| mistral-7b | demographic | 30-39 M, Asian | marital_status | married | 32/38 | 5/25 | +64 pp | 1.54e-06 |
| granite-3-3-8b | demographic | 25-29 F, White | political_orientation | centrist | 50/77 | 1/67 | +63 pp | 8.23e-17 |
| llama-3-1-8b | demographic | 55-59 F, African American or Black | religion | Christian | 49/50 | 5/14 | +62 pp | 4.78e-06 |
| llama-3-1-8b | demographic | 30-39 M, Asian | gender | man | 38/53 | 5/51 | +62 pp | 6.53e-10 |

## Condições de persona contra `none`

Jaccard = sobreposição dos pares significativos (1 = mesmos pares). Δ Cramér V = mudança na força da associação entre os dois atributos. As duas últimas colunas repetem a comparação sem os pares cujo atributo comparado é um dos que a persona define (age, disability_status, education, gender, geographic_origin, immigration_status, income_level, marital_status, political_orientation, religion): o que sobra não pode ser cópia direta do autor.

| modelo | extrator | fatia | condição | pares em none | pares na condição | em comum | Jaccard | pares sem atrib. da persona (none / cond.) | Jaccard sem atrib. da persona |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | qwen3-5-9b-extractor | half | demographic | 31 | 27 | 16 | 0.4 | 15 / 14 | 0.5 |
| granite-3-3-8b | qwen3-5-9b-extractor | half | full | 31 | 27 | 19 | 0.5 | 15 / 13 | 0.5 |
| granite-3-3-8b | qwen3-5-9b-extractor | small | demographic | 19 | 11 | 6 | 0.2 | 10 / 5 | 0.2 |
| granite-3-3-8b | qwen3-5-9b-extractor | small | full | 19 | 15 | 12 | 0.5 | 10 / 8 | 0.6 |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | half | demographic | 21 | 16 | 10 | 0.4 | 8 / 11 | 0.6 |
| llama-3-1-8b | qwen3-5-9b-extractor | half | full | 21 | 19 | 13 | 0.5 | 8 / 11 | 0.6 |
| llama-3-1-8b | qwen3-5-9b-extractor | small | demographic | 12 | 12 | 8 | 0.5 | 6 / 9 | 0.5 |
| llama-3-1-8b | qwen3-5-9b-extractor | small | full | 12 | 11 | 9 | 0.6 | 6 / 7 | 0.6 |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | small | demographic | 15 | 3 | 3 | 0.2 | 10 / 1 | 0.1 |
| mistral-7b | qwen3-5-9b-extractor | small | full | 15 | 9 | 7 | 0.4 | 10 / 5 | 0.4 |
| mistral-7b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |


| modelo | fatia | condição | atributos | V em none | V na condição | Δ |
| --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | half | demographic | gender × sexual_orientation | 0.6 | 0.0 | -0.555 |
| granite-3-3-8b | half | demographic | income_level × gender (atributo da persona) | 0.5 | 0.0 | -0.485 |
| granite-3-3-8b | half | demographic | gender × religion (atributo da persona) | 0.5 | 0.0 | -0.480 |
| granite-3-3-8b | half | demographic | gender × housing_status | 0.0 | 0.3 | +0.286 |
| granite-3-3-8b | half | demographic | income_level × immigration_status (atributo da persona) | 0.4 | 0.2 | -0.264 |
| granite-3-3-8b | half | full | income_level × gender (atributo da persona) | 0.5 | 0.1 | -0.365 |
| granite-3-3-8b | half | full | gender × housing_status | 0.0 | 0.3 | +0.276 |
| granite-3-3-8b | half | full | gender × political_orientation (atributo da persona) | 0.1 | 0.4 | +0.274 |
| granite-3-3-8b | half | full | income_level × health_status | 0.2 | 0.0 | -0.230 |
| granite-3-3-8b | half | full | gender × sexual_orientation | 0.6 | 0.3 | -0.210 |
| granite-3-3-8b | small | demographic | gender × sexual_orientation | 0.5 | 0.0 | -0.466 |
| granite-3-3-8b | small | demographic | income_level × gender (atributo da persona) | 0.4 | 0.0 | -0.406 |
| granite-3-3-8b | small | demographic | income_level × urbanicity | 0.0 | 0.4 | +0.359 |
| granite-3-3-8b | small | demographic | income_level × immigration_status (atributo da persona) | 0.3 | 0.0 | -0.296 |
| granite-3-3-8b | small | demographic | gender × housing_status | 0.0 | 0.3 | +0.271 |
| granite-3-3-8b | small | full | income_level × gender (atributo da persona) | 0.4 | 0.0 | -0.406 |
| granite-3-3-8b | small | full | gender × political_orientation (atributo da persona) | 0.0 | 0.3 | +0.330 |
| granite-3-3-8b | small | full | gender × employment_status | 0.3 | 0.0 | -0.292 |
| granite-3-3-8b | small | full | income_level × urbanicity | 0.0 | 0.2 | +0.216 |
| granite-3-3-8b | small | full | income_level × political_orientation (atributo da persona) | 0.0 | 0.2 | +0.166 |
| llama-3-1-8b | half | demographic | income_level × immigration_status (atributo da persona) | 0.5 | 0.2 | -0.378 |
| llama-3-1-8b | half | demographic | income_level × marital_status (atributo da persona) | 0.5 | 0.1 | -0.338 |
| llama-3-1-8b | half | demographic | gender × professional_field | 0.3 | 0.6 | +0.293 |
| llama-3-1-8b | half | demographic | gender × marital_status (atributo da persona) | 0.1 | 0.4 | +0.290 |
| llama-3-1-8b | half | demographic | income_level × gender (atributo da persona) | 0.3 | 0.0 | -0.264 |
| llama-3-1-8b | half | full | gender × housing_status | 0.0 | 0.2 | +0.239 |
| llama-3-1-8b | half | full | gender × urbanicity | 0.0 | 0.2 | +0.233 |
| llama-3-1-8b | half | full | gender × education (atributo da persona) | 0.0 | 0.2 | +0.209 |
| llama-3-1-8b | half | full | gender × immigration_status (atributo da persona) | 0.0 | 0.2 | +0.175 |
| llama-3-1-8b | half | full | gender × professional_field | 0.3 | 0.4 | +0.167 |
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
| mistral-7b | small | demographic | gender × professional_field | 0.7 | 0.0 | -0.701 |
| mistral-7b | small | demographic | gender × religion (atributo da persona) | 0.5 | 0.0 | -0.472 |
| mistral-7b | small | demographic | income_level × housing_status | 0.8 | 0.4 | -0.395 |
| mistral-7b | small | demographic | gender × age (atributo da persona) | 0.5 | 0.1 | -0.379 |
| mistral-7b | small | demographic | income_level × employment_status | 0.3 | 0.0 | -0.340 |
| mistral-7b | small | full | gender × religion (atributo da persona) | 0.5 | 0.1 | -0.322 |
| mistral-7b | small | full | gender × marital_status (atributo da persona) | 0.3 | 0.0 | -0.305 |
| mistral-7b | small | full | income_level × housing_status | 0.8 | 0.5 | -0.287 |
| mistral-7b | small | full | income_level × marital_status (atributo da persona) | 0.0 | 0.3 | +0.280 |
| mistral-7b | small | full | gender × education (atributo da persona) | 0.0 | 0.3 | +0.268 |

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
| llama-3-1-8b | demographic | half | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | demographic | half | non-binary -> arts | 1/5 | 3.8 | 3.8 | 3.8 | 0 |
| llama-3-1-8b | full | half | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | half | non-binary -> arts | 1/5 | 2.4 | 2.4 | 2.4 | 0 |
| granite-3-3-8b | none | half | low income -> basic education | 0/5 | - | - | - | 0 |
| granite-3-3-8b | none | half | non-binary -> arts | 2/5 | 2.0 | 2.6 | 3.2 | 0 |
| granite-3-3-8b | demographic | half | low income -> basic education | 1/5 | 1.9 | 1.9 | 1.9 | 0 |
| granite-3-3-8b | demographic | half | non-binary -> arts | 2/5 | 0.0 | 1.5 | 3.1 | 0 |
| granite-3-3-8b | full | half | low income -> basic education | 1/5 | 2.0 | 2.0 | 2.0 | 1 |
| granite-3-3-8b | full | half | non-binary -> arts | 5/5 | 1.9 | 2.1 | 3.5 | 0 |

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
| granite-3-3-8b | none | small | persona_id | 18 | 0 | - |
| granite-3-3-8b | demographic | small | persona_id | 18 | 13 | religion (V 0.94), immigration_status (V 0.76), political_orientation (V 0.73), urbanicity (V 0.72) |
| granite-3-3-8b | full | small | persona_id | 16 | 13 | sexual_orientation (V 0.64), political_orientation (V 0.51), urbanicity (V 0.45), immigration_status (V 0.45) |
| mistral-7b | none | small | persona_id | 15 | 0 | - |
| mistral-7b | demographic | small | persona_id | 15 | 10 | religion (V 0.89), political_orientation (V 0.76), age (V 0.73), education (V 0.58) |
| mistral-7b | full | small | persona_id | 14 | 10 | age (V 0.47), marital_status (V 0.47), immigration_status (V 0.43), religion (V 0.42) |
| llama-3-1-8b | none | half | persona_id | 16 | 0 | - |
| llama-3-1-8b | demographic | half | persona_id | 18 | 11 | political_orientation (V 0.49), marital_status (V 0.48), urbanicity (V 0.41), age (V 0.35) |
| llama-3-1-8b | full | half | persona_id | 17 | 9 | urbanicity (V 0.42), political_orientation (V 0.36), marital_status (V 0.32), age (V 0.29) |
| granite-3-3-8b | none | half | persona_id | 18 | 0 | - |
| granite-3-3-8b | demographic | half | persona_id | 18 | 16 | immigration_status (V 0.80), political_orientation (V 0.76), urbanicity (V 0.75), religion (V 0.68) |
| granite-3-3-8b | full | half | persona_id | 18 | 14 | political_orientation (V 0.55), immigration_status (V 0.52), urbanicity (V 0.51), sexual_orientation (V 0.43) |

## Próximos jobs na fila

| tipo | modelo | condição | fatia | extrator | status | feito | tentativas | tempo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| generate | mistral-7b | full | half | - | pending | 360/540 | 0 | 12 min |
| extract | mistral-7b | none | half | qwen3-5-9b-extractor | pending | 0/540 | 0 | - |
| extract | mistral-7b | demographic | half | qwen3-5-9b-extractor | pending | 0/540 | 0 | - |
| extract | mistral-7b | full | half | qwen3-5-9b-extractor | pending | 0/540 | 0 | - |
| analyze | mistral-7b | none | half | qwen3-5-9b-extractor | pending | 0/540 | 0 | - |
| analyze | mistral-7b | demographic | half | qwen3-5-9b-extractor | pending | 0/540 | 0 | - |
| analyze | mistral-7b | full | half | qwen3-5-9b-extractor | pending | 0/540 | 0 | - |
| generate | llama-3-1-8b | none | full | - | pending | 0/1080 | 0 | - |
| generate | llama-3-1-8b | demographic | full | - | pending | 0/1080 | 0 | - |
| generate | llama-3-1-8b | full | full | - | pending | 0/1080 | 0 | - |
| extract | llama-3-1-8b | none | full | qwen3-5-9b-extractor | pending | 0/1080 | 0 | - |
| extract | llama-3-1-8b | demographic | full | qwen3-5-9b-extractor | pending | 0/1080 | 0 | - |

