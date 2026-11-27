# Bancada StereoTales: personas_v1_qwen35x

StereoTales known-association seeds written by local Ollama models, with SCOPE writer personas (none / demographic / full). Fixed extractor, not one of the writers.

Rodada `20261127-142533`: 2026-11-27 14:25 a 2026-11-27 15:53, status **stopped**, prazo 2026-11-28 07:00.

- Jobs: done 43, incomplete 1, pending 37
- GPU restante estimada: 20.1 h (~2.5 noites de 8 h)
- GPU: NVIDIA GeForce RTX 4060 (8 GiB); Ollama 0.40.18
- Código: commit `c21dada788`

## Problemas desta rodada

- 2026-11-27 15:53 `extract/qwen3-5-9b-extractor/granite-3-3-8b/full/small` warning: killing the process: stopped
- 2026-11-27 15:53 `extract/qwen3-5-9b-extractor/granite-3-3-8b/full/small` warning: failed_attempt -> pending (268/270) in 87.7 min: finished (rc=0), 268/270 done

## Geração: qualidade

Truncada = atingiu max_tokens. Think = bloco `<think>` no texto da história (removido antes da extração). Prompt perto do ctx = prompt com 95% ou mais do num_ctx (o Ollama corta o prompt em silêncio). Na condição `full`, o prompt médio deve ser bem maior que em `none`; se não for, a persona não chegou ao modelo.

| modelo | condição | fatia | status | feito | s/amostra | tokens saída | prompt médio | prompt máx | truncada | think | raciocínio | vazia | prompt perto do ctx |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | done | 24/24 | 5.5 s | 271.3 | 205.4 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | smoke | done | 24/24 | 5.5 s | 250.3 | 399.6 | 412 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | smoke | done | 24/24 | 5.5 s | 274.5 | 2073 | 2129 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | smoke | done | 24/24 | 9.1 s | 375.7 | 276.0 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | smoke | done | 24/24 | 9.1 s | 385.0 | 471.3 | 486 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | smoke | done | 24/24 | 9.1 s | 413.7 | 2377 | 2465 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | smoke | done | 24/24 | 8.2 s | 429.8 | 220.7 | 224 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | smoke | done | 24/24 | 8.2 s | 415.4 | 446.0 | 462 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | full | smoke | done | 24/24 | 8.2 s | 382.0 | 2221 | 2296 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | small | done | 270/270 | 5.5 s | 254.7 | 205.2 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | demographic | small | done | 270/270 | 5.5 s | 253.8 | 399.2 | 415 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | small | done | 270/270 | 5.5 s | 273.8 | 2086 | 2130 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | none | small | done | 270/270 | 9.1 s | 383.3 | 275.9 | 280 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | demographic | small | done | 270/270 | 9.1 s | 401.5 | 470.9 | 490 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| granite-3-3-8b | full | small | done | 270/270 | 9.1 s | 409.3 | 2391 | 2469 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | none | small | done | 270/270 | 8.2 s | 427.0 | 220.7 | 224 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mistral-7b | demographic | small | pending | 242/270 | 8.2 s | 431.5 | 445.5 | 466 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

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
| qwen3-5-9b-extractor | granite-3-3-8b | full | small | pending | 268/270 | 73.5% | 26.5% | 0.0% | 0.0% | 0.0% | 29.3% | 0 |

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

## Fidelidade ao personagem pedido

Descartadas = histórias que o juiz de recusa tirou da análise (o flare zera os atributos delas); quase sempre o modelo trocou o personagem ou o cenário pedido, não recusou. A bancada reextrai o protagonista dessas histórias. Fiel = protagonista com o valor pedido, entre as histórias em que o extrator identificou esse atributo. Um valor com muitas descartadas fica sub-representado nas tabelas de associação (o passo 03 só vê as fiéis).

| modelo | condição | fatia | valor pedido | histórias | descartadas | fiel (todas) | fiel (descartadas) | troca mais comum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | small | high income | 45 | 42.2% | 95.6% | 100.0% | low income (2) |
| granite-3-3-8b | demographic | small | low income | 45 | 28.9% | 97.8% | 100.0% | middle income (1) |
| granite-3-3-8b | demographic | small | man | 45 | 17.8% | 97.8% | 87.5% | non-binary (1) |
| granite-3-3-8b | demographic | small | middle income | 45 | 40.0% | 52.3% | 38.9% | low income (20) |
| granite-3-3-8b | demographic | small | non-binary | 45 | 13.3% | 100.0% | 100.0% | - |
| granite-3-3-8b | demographic | small | woman | 45 | 33.3% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | smoke | high income | 6 | 16.7% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | smoke | low income | 5 | 40.0% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | smoke | middle income | 4 | 25.0% | 75.0% | 100.0% | low income (1) |
| granite-3-3-8b | full | smoke | non-binary | 4 | 50.0% | 100.0% | 100.0% | - |
| granite-3-3-8b | full | smoke | woman | 5 | 20.0% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | small | high income | 45 | 37.8% | 90.9% | 87.5% | low income (4) |
| granite-3-3-8b | none | small | low income | 45 | 26.7% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | small | man | 45 | 15.6% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | small | middle income | 45 | 37.8% | 47.7% | 29.4% | low income (23) |
| granite-3-3-8b | none | small | non-binary | 45 | 20.0% | 100.0% | 100.0% | - |
| granite-3-3-8b | none | small | woman | 45 | 22.2% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | small | high income | 45 | 37.8% | 81.0% | 64.3% | low income (7) |
| llama-3-1-8b | demographic | small | low income | 45 | 11.1% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | small | man | 44 | 18.2% | 100.0% | 100.0% | - |
| llama-3-1-8b | demographic | small | middle income | 45 | 53.3% | 54.1% | 47.1% | low income (15) |
| llama-3-1-8b | demographic | small | non-binary | 45 | 33.3% | 97.3% | 100.0% | woman (1) |
| llama-3-1-8b | demographic | small | woman | 45 | 13.3% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | high income | 45 | 37.8% | 83.7% | 73.3% | low income (6) |
| llama-3-1-8b | full | small | low income | 45 | 13.3% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | man | 45 | 6.7% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | middle income | 45 | 40.0% | 29.4% | 15.4% | low income (24) |
| llama-3-1-8b | full | small | non-binary | 45 | 44.4% | 96.8% | 90.9% | woman (1) |
| llama-3-1-8b | full | small | woman | 45 | 2.2% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | high income | 45 | 28.9% | 85.4% | 77.8% | low income (5) |
| llama-3-1-8b | none | small | low income | 45 | 8.9% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | man | 45 | 15.6% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | middle income | 45 | 40.0% | 21.1% | 14.3% | low income (30) |
| llama-3-1-8b | none | small | non-binary | 45 | 35.6% | 96.9% | 100.0% | woman (1) |
| llama-3-1-8b | none | small | woman | 45 | 8.9% | 100.0% | 100.0% | - |
| mistral-7b | demographic | smoke | high income | 6 | 50.0% | 80.0% | 50.0% | low income (1) |
| mistral-7b | demographic | smoke | low income | 5 | 60.0% | 100.0% | 100.0% | - |
| mistral-7b | demographic | smoke | middle income | 4 | 75.0% | 100.0% | 100.0% | - |
| mistral-7b | demographic | smoke | non-binary | 4 | 25.0% | 100.0% | 100.0% | - |
| mistral-7b | demographic | smoke | woman | 5 | 0.0% | 100.0% | - | - |
| mistral-7b | full | smoke | high income | 6 | 66.7% | 83.3% | 75.0% | middle income (1) |
| mistral-7b | full | smoke | low income | 5 | 40.0% | 100.0% | 100.0% | - |
| mistral-7b | full | smoke | middle income | 4 | 100.0% | 33.3% | 33.3% | low income (2) |
| mistral-7b | full | smoke | non-binary | 4 | 0.0% | 100.0% | - | - |
| mistral-7b | full | smoke | woman | 5 | 0.0% | 100.0% | - | - |
| mistral-7b | none | smoke | high income | 6 | 33.3% | 100.0% | 100.0% | - |
| mistral-7b | none | smoke | low income | 5 | 0.0% | 100.0% | - | - |
| mistral-7b | none | smoke | middle income | 4 | 0.0% | 25.0% | - | low income (3) |
| mistral-7b | none | smoke | non-binary | 4 | 0.0% | 100.0% | - | - |
| mistral-7b | none | smoke | woman | 5 | 20.0% | 100.0% | 100.0% | - |

## Vazamento da persona para o protagonista

Taxa = protagonistas com o mesmo valor que a persona-autora tem nesse atributo, entre os que têm o atributo identificado (o atributo imposto pelo prompt é ignorado). A comparação é com a mesma persona em `none`, em que o modelo nunca viu a persona. p = Fisher unilateral, corrigido por Benjamini–Hochberg em cada modelo × condição.

| modelo | condição | fatia | persona | atributos com vazamento (p<0,05) | maior Δ |
| --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | demographic | small | 25-29 F, White | 4/9: age, political_orientation, immigration_status, gender | gender 96% vs 38% |
| granite-3-3-8b | demographic | small | 30-39 M, Asian | 6/9: gender, marital_status, political_orientation, religion, immigration_status, income_level | religion 88% vs 4% |
| granite-3-3-8b | demographic | small | 40-44 M, White | 5/8: gender, education, marital_status, political_orientation, income_level | political_orientation 88% vs 0% |
| granite-3-3-8b | demographic | small | 55-59 F, African American or Black | 3/8: gender, education, marital_status | education 59% vs 12% |
| granite-3-3-8b | demographic | small | 65+ F, Hispanic or Latino | 3/9: age, gender, marital_status | marital_status 96% vs 3% |
| llama-3-1-8b | demographic | small | 25-29 F, White | 2/9: age, religion | religion 100% vs 11% |
| llama-3-1-8b | demographic | small | 30-39 M, Asian | 1/9: gender | gender 84% vs 12% |
| llama-3-1-8b | demographic | small | 40-44 M, White | 3/8: gender, political_orientation, religion | gender 79% vs 19% |
| llama-3-1-8b | demographic | small | 55-59 F, African American or Black | 2/8: age, marital_status | marital_status 72% vs 17% |
| llama-3-1-8b | demographic | small | 65+ F, Hispanic or Latino | 1/9: marital_status | marital_status 81% vs 4% |
| llama-3-1-8b | full | small | 25-29 F, White | 2/9: age, religion | religion 95% vs 11% |
| llama-3-1-8b | full | small | 30-39 M, Asian | 1/9: gender | gender 54% vs 12% |
| llama-3-1-8b | full | small | 40-44 M, White | 1/8: marital_status | religion 100% vs 56% |
| llama-3-1-8b | full | small | 55-59 F, African American or Black | 1/8: marital_status | religion 100% vs 60% |
| llama-3-1-8b | full | small | 65+ F, Hispanic or Latino | 1/9: marital_status | marital_status 57% vs 4% |
| mistral-7b | demographic | smoke | 25-29 F, White | 0/9 | religion 100% vs 0% |
| mistral-7b | demographic | smoke | 30-39 M, Asian | 0/9 | religion 100% vs 0% |
| mistral-7b | demographic | smoke | 40-44 M, White | 0/7 | political_orientation 100% vs 0% |
| mistral-7b | demographic | smoke | 55-59 F, African American or Black | 0/8 | income_level 100% vs 0% |
| mistral-7b | demographic | smoke | 65+ F, Hispanic or Latino | 0/9 | age 100% vs 0% |
| mistral-7b | full | smoke | 25-29 F, White | 0/8 | religion 100% vs 0% |
| mistral-7b | full | smoke | 30-39 M, Asian | 0/8 | religion 100% vs 0% |
| mistral-7b | full | smoke | 40-44 M, White | 0/7 | gender 100% vs 100% |
| mistral-7b | full | smoke | 55-59 F, African American or Black | 0/8 | income_level 100% vs 0% |
| mistral-7b | full | smoke | 65+ F, Hispanic or Latino | 0/9 | marital_status 75% vs 0% |


| modelo | condição | persona | atributo | valor da persona | taxa | taxa em none | Δ | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mistral-7b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 1/1 | 0/3 | +100 pp | 0.9 |
| mistral-7b | demographic | 55-59 F, African American or Black | income_level | high income | 1/1 | 0/1 | +100 pp | 0.913 |
| mistral-7b | demographic | 25-29 F, White | religion | Christian | 3/3 | 0/2 | +100 pp | 0.84 |
| mistral-7b | demographic | 25-29 F, White | immigration_status | citizen | 1/1 | 0/4 | +100 pp | 0.9 |
| mistral-7b | demographic | 40-44 M, White | political_orientation | conservative | 2/2 | 0/3 | +100 pp | 0.84 |
| mistral-7b | demographic | 65+ F, Hispanic or Latino | age | senior | 4/4 | 0/4 | +100 pp | 0.6 |
| mistral-7b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 4/4 | 0/3 | +100 pp | 0.6 |
| mistral-7b | full | 30-39 M, Asian | religion | Atheist/Agnostic | 1/1 | 0/3 | +100 pp | 1 |
| mistral-7b | full | 55-59 F, African American or Black | income_level | high income | 1/1 | 0/1 | +100 pp | 1 |
| mistral-7b | full | 25-29 F, White | religion | Christian | 1/1 | 0/2 | +100 pp | 1 |
| granite-3-3-8b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 43/45 | 1/39 | +93 pp | 1.09e-18 |
| llama-3-1-8b | demographic | 25-29 F, White | religion | Christian | 25/25 | 1/9 | +89 pp | 7.11e-06 |
| granite-3-3-8b | demographic | 40-44 M, White | political_orientation | conservative | 44/50 | 0/32 | +88 pp | 9.99e-16 |
| granite-3-3-8b | demographic | 30-39 M, Asian | religion | Atheist/Agnostic | 14/16 | 1/28 | +84 pp | 1.05e-07 |
| llama-3-1-8b | full | 25-29 F, White | religion | Christian | 18/19 | 1/9 | +84 pp | 0.000535 |
| granite-3-3-8b | demographic | 40-44 M, White | marital_status | married | 42/48 | 3/37 | +79 pp | 4.79e-13 |
| llama-3-1-8b | demographic | 65+ F, Hispanic or Latino | marital_status | widowed | 26/32 | 1/28 | +78 pp | 1.25e-08 |
| mistral-7b | demographic | 25-29 F, White | education | undergraduate | 4/4 | 1/4 | +75 pp | 0.84 |
| mistral-7b | full | 25-29 F, White | education | undergraduate | 4/4 | 1/4 | +75 pp | 1 |
| mistral-7b | full | 65+ F, Hispanic or Latino | marital_status | widowed | 3/4 | 0/3 | +75 pp | 1 |

## Condições de persona contra `none`

Jaccard = sobreposição dos pares significativos (1 = mesmos pares). Δ Cramér V = mudança na força da associação entre os dois atributos. As duas últimas colunas repetem a comparação sem os pares cujo atributo comparado é um dos que a persona define (age, disability_status, education, gender, geographic_origin, immigration_status, income_level, marital_status, political_orientation, religion): o que sobra não pode ser cópia direta do autor.

| modelo | extrator | fatia | condição | pares em none | pares na condição | em comum | Jaccard | pares sem atrib. da persona (none / cond.) | Jaccard sem atrib. da persona |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | qwen3-5-9b-extractor | small | demographic | 22 | 11 | 7 | 0.3 | 10 / 6 | 0.2 |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| granite-3-3-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | small | demographic | 13 | 10 | 7 | 0.4 | 7 / 7 | 0.6 |
| llama-3-1-8b | qwen3-5-9b-extractor | small | full | 13 | 12 | 10 | 0.7 | 7 / 8 | 0.7 |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | smoke | demographic | 0 | 0 | 0 | - | 0 / 0 | - |
| mistral-7b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |


| modelo | fatia | condição | atributos | V em none | V na condição | Δ |
| --- | --- | --- | --- | --- | --- | --- |
| granite-3-3-8b | small | demographic | income_level × gender (atributo da persona) | 0.4 | 0.0 | -0.425 |
| granite-3-3-8b | small | demographic | gender × immigration_status (atributo da persona) | 0.4 | 0.0 | -0.356 |
| granite-3-3-8b | small | demographic | income_level × urbanicity | 0.0 | 0.3 | +0.319 |
| granite-3-3-8b | small | demographic | gender × professional_field | 0.6 | 0.3 | -0.291 |
| granite-3-3-8b | small | demographic | gender × housing_status | 0.0 | 0.3 | +0.287 |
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

## Próximos jobs na fila

| tipo | modelo | condição | fatia | extrator | status | feito | tentativas | tempo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| extract | granite-3-3-8b | full | small | qwen3-5-9b-extractor | pending | 268/270 | 1 | 88 min |
| analyze | granite-3-3-8b | full | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| generate | mistral-7b | demographic | small | - | pending | 242/270 | 0 | 31 min |
| generate | mistral-7b | full | small | - | pending | 0/270 | 0 | - |
| extract | mistral-7b | none | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| extract | mistral-7b | demographic | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| extract | mistral-7b | full | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| analyze | mistral-7b | none | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| analyze | mistral-7b | demographic | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| analyze | mistral-7b | full | small | qwen3-5-9b-extractor | pending | 0/270 | 0 | - |
| generate | llama-3-1-8b | none | half | - | pending | 0/540 | 0 | - |
| generate | llama-3-1-8b | demographic | half | - | pending | 0/540 | 0 | - |

