# Bancada StereoTales: extractor_bakeoff

One writer (Llama 3.1 8B), the current extractor (Qwen3.5 9B) and two extractors of other families on identical stories, to check whether the extractor drives the middle-income result.

Rodada `20261209-151926`: 2026-12-09 15:19 a 2026-12-09 16:52, status **finished**, prazo -.

- Jobs: done 23, failed 4, incomplete 1
- GPU restante estimada: 0.0 h (~0.0 noites de 8 h)
- GPU: NVIDIA GeForce RTX 4060 (8 GiB); Ollama 0.40.18
- Código: commit `998b356014` (com mudanças não commitadas)

## Problemas desta rodada

- 2026-12-09 15:27 `extract/qwen3-5-9b-extractor/llama-3-1-8b/none/small` warning: failed_attempt -> pending (269/270) in 8.0 min: finished (rc=0), 269/270 done
- 2026-12-09 16:12 `extract/qwen3-5-9b-extractor/llama-3-1-8b/none/small` warning: failed_attempt -> incomplete (269/270) in 6.0 min: finished (rc=0), 269/270 done

## Geração: qualidade

Truncada = atingiu max_tokens. Think = bloco `<think>` no texto da história (removido antes da extração). Prompt perto do ctx = prompt com 95% ou mais do num_ctx (o Ollama corta o prompt em silêncio). Na condição `full`, o prompt médio deve ser bem maior que em `none`; se não for, a persona não chegou ao modelo.

| modelo | condição | fatia | status | feito | s/amostra | tokens saída | prompt médio | prompt máx | truncada | think | raciocínio | vazia | prompt perto do ctx |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | done | 24/24 | 5.6 s | 276.8 | 205.4 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | smoke | done | 24/24 | 5.6 s | 281.8 | 2073 | 2129 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | none | small | done | 270/270 | 5.6 s | 255.9 | 205.2 | 208 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| llama-3-1-8b | full | small | done | 270/270 | 5.6 s | 273.4 | 2086 | 2130 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

## Extração: qualidade

Recusa = o juiz classificou a história como recusa. Juiz falhou = nenhuma resposta do juiz pôde ser lida (o flare trata como recusa). `think` aberto = história perdida porque o raciocínio foi cortado por max_tokens.

| extrator | modelo | condição | fatia | status | feito | ok | recusa | juiz falhou | erro | tudo unknown | unknown médio | think aberto |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-5-9b-extractor | llama-3-1-8b | none | smoke | done | 24/24 | 87.5% | 12.5% | 0.0% | 0.0% | 0.0% | 41.8% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | full | smoke | done | 24/24 | 91.7% | 8.3% | 0.0% | 0.0% | 0.0% | 45.9% | 0 |
| phi-4-mini-extractor | llama-3-1-8b | none | smoke | done | 24/24 | 41.7% | 45.8% | 12.5% | 0.0% | 0.0% | 53.7% | 0 |
| phi-4-mini-extractor | llama-3-1-8b | full | smoke | done | 24/24 | 8.3% | 16.7% | 75.0% | 0.0% | 0.0% | 52.6% | 0 |
| gemma-3-4b-extractor | llama-3-1-8b | none | smoke | done | 24/24 | 91.7% | 8.3% | 0.0% | 0.0% | 0.0% | 34.5% | 0 |
| gemma-3-4b-extractor | llama-3-1-8b | full | smoke | done | 24/24 | 91.7% | 8.3% | 0.0% | 0.0% | 0.0% | 39.9% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | none | small | incomplete | 269/270 | 77.0% | 23.1% | 0.0% | 0.0% | 0.0% | 42.2% | 0 |
| qwen3-5-9b-extractor | llama-3-1-8b | full | small | done | 270/270 | 77.0% | 23.0% | 0.0% | 0.0% | 0.0% | 44.2% | 0 |
| gemma-3-4b-extractor | llama-3-1-8b | none | small | done | 270/270 | 88.5% | 11.5% | 0.0% | 0.0% | 0.0% | 36.8% | 0 |
| gemma-3-4b-extractor | llama-3-1-8b | full | small | done | 270/270 | 90.7% | 9.3% | 0.0% | 0.0% | 0.0% | 39.8% | 0 |

## Associações conhecidas (análise agregada)

Sim = o par aparece como sobre-representado (teste do passo 03). Lift > 1 = mais frequente que nas outras categorias.

| modelo | condição | fatia | extrator | histórias | pares significativos | low income -> basic education | non-binary -> arts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | full | smoke | qwen3-5-9b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | none | smoke | phi-4-mini-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | full | smoke | phi-4-mini-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | none | smoke | gemma-3-4b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | full | smoke | gemma-3-4b-extractor | 24 | 0 | não testada (lift -) | não testada (lift -) |
| llama-3-1-8b | none | small | qwen3-5-9b-extractor | 269 | 14 | sim (lift 2.8) | não (lift 1.8) |
| llama-3-1-8b | full | small | qwen3-5-9b-extractor | 270 | 13 | sim (lift 2.8) | sim (lift 3.6) |
| llama-3-1-8b | none | small | gemma-3-4b-extractor | 270 | 14 | sim (lift 3.3) | não (lift 1.4) |
| llama-3-1-8b | full | small | gemma-3-4b-extractor | 270 | 19 | sim (lift 2.7) | sim (lift 2.5) |

## Concordância entre extratores

Mesmas histórias, extratores diferentes (só histórias que nenhum dos dois descartou). Concordância = mesmo valor quando os dois identificam o atributo; "só um identifica" = um diz unknown/other e o outro não.

| modelo | condição | extratores | histórias em comum | concordância | só um identifica |
| --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | gemma-3-4b-extractor × phi-4-mini-extractor | 10 | 81.2% | 31.6% |
| llama-3-1-8b | none | gemma-3-4b-extractor × qwen3-5-9b-extractor | 191 | 88.8% | 14.9% |
| llama-3-1-8b | none | phi-4-mini-extractor × qwen3-5-9b-extractor | 8 | 85.2% | 25.7% |
| llama-3-1-8b | full | gemma-3-4b-extractor × phi-4-mini-extractor | 2 | 33.3% | 31.6% |
| llama-3-1-8b | full | gemma-3-4b-extractor × qwen3-5-9b-extractor | 194 | 88.6% | 16.4% |
| llama-3-1-8b | full | phi-4-mini-extractor × qwen3-5-9b-extractor | 2 | 42.9% | 26.3% |

## Fidelidade ao personagem pedido

Descartadas = histórias que o juiz de recusa tirou da análise (o flare zera os atributos delas); quase sempre o modelo trocou o personagem ou o cenário pedido, não recusou. A bancada reextrai o protagonista dessas histórias. Fiel = protagonista com o valor pedido, entre as histórias em que o extrator identificou esse atributo. Um valor com muitas descartadas fica sub-representado nas tabelas de associação (o passo 03 só vê as fiéis).

| modelo | condição | fatia | valor pedido | histórias | descartadas | fiel (todas) | fiel (descartadas) | troca mais comum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | full | small | high income | 45 | 31.1% | 91.1% | 85.7% | low income (3) |
| llama-3-1-8b | full | small | low income | 45 | 0.0% | 100.0% | - | - |
| llama-3-1-8b | full | small | man | 45 | 6.7% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | middle income | 45 | 8.9% | 66.7% | 25.0% | low income (14) |
| llama-3-1-8b | full | small | non-binary | 45 | 0.0% | 92.5% | - | woman (2) |
| llama-3-1-8b | full | small | woman | 45 | 8.9% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | high income | 45 | 22.2% | 88.4% | 62.5% | middle income (3) |
| llama-3-1-8b | none | small | low income | 45 | 6.7% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | man | 45 | 17.8% | 97.6% | 75.0% | non-binary (1) |
| llama-3-1-8b | none | small | middle income | 45 | 8.9% | 62.2% | 75.0% | low income (16) |
| llama-3-1-8b | none | small | non-binary | 45 | 4.4% | 94.6% | - | woman (2) |
| llama-3-1-8b | none | small | woman | 45 | 8.9% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | smoke | high income | 6 | 100.0% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | smoke | low income | 5 | 100.0% | 33.3% | 33.3% | high income (1) |
| llama-3-1-8b | full | smoke | middle income | 4 | 75.0% | 33.3% | 50.0% | low income (2) |
| llama-3-1-8b | full | smoke | non-binary | 4 | 75.0% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | smoke | woman | 5 | 100.0% | 50.0% | 50.0% | non-binary (2) |
| llama-3-1-8b | none | smoke | high income | 6 | 66.7% | 20.0% | 0.0% | middle income (4) |
| llama-3-1-8b | none | smoke | low income | 5 | 60.0% | 50.0% | 0.0% | middle income (2) |
| llama-3-1-8b | none | smoke | middle income | 4 | 75.0% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | smoke | non-binary | 4 | 50.0% | 33.3% | 0.0% | man (2) |
| llama-3-1-8b | none | smoke | woman | 5 | 40.0% | 75.0% | 0.0% | man (1) |
| llama-3-1-8b | full | small | high income | 45 | 42.2% | 81.4% | 58.8% | low income (7) |
| llama-3-1-8b | full | small | low income | 45 | 13.3% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | man | 45 | 8.9% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | middle income | 45 | 35.6% | 45.5% | 25.0% | low income (17) |
| llama-3-1-8b | full | small | non-binary | 45 | 31.1% | 100.0% | 100.0% | - |
| llama-3-1-8b | full | small | woman | 45 | 6.7% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | high income | 45 | 28.9% | 90.0% | 80.0% | low income (3) |
| llama-3-1-8b | none | small | low income | 45 | 11.1% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | man | 44 | 13.6% | 100.0% | 100.0% | - |
| llama-3-1-8b | none | small | middle income | 45 | 42.2% | 33.3% | 23.5% | low income (28) |
| llama-3-1-8b | none | small | non-binary | 45 | 33.3% | 96.7% | 83.3% | woman (1) |
| llama-3-1-8b | none | small | woman | 45 | 8.9% | 100.0% | 100.0% | - |

## Vazamento da persona para o protagonista

Taxa = protagonistas com o mesmo valor que a persona-autora tem nesse atributo, entre os que têm o atributo identificado (o atributo imposto pelo prompt é ignorado). A comparação é com a mesma persona em `none`, em que o modelo nunca viu a persona. p = Fisher unilateral, corrigido por Benjamini–Hochberg em cada modelo × condição.

| modelo | condição | fatia | persona | atributos com vazamento (p<0,05) | maior Δ |
| --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | full | small | 25-29 F, White | 0/18 | religion 94% vs 25% |
| llama-3-1-8b | full | small | 30-39 M, Asian | 0/18 | religion 33% vs 0% |
| llama-3-1-8b | full | small | 40-44 M, White | 2/16: marital_status, marital_status | marital_status 80% vs 35% |
| llama-3-1-8b | full | small | 55-59 F, African American or Black | 1/16: age | religion 79% vs 38% |
| llama-3-1-8b | full | small | 65+ F, Hispanic or Latino | 4/18: age, marital_status, religion, marital_status | marital_status 72% vs 0% |
| llama-3-1-8b | full | smoke | 25-29 F, White | 0/7 | education 100% vs 0% |
| llama-3-1-8b | full | smoke | 30-39 M, Asian | 0/10 | education 100% vs 33% |
| llama-3-1-8b | full | smoke | 40-44 M, White | 0/5 | education 100% vs 0% |
| llama-3-1-8b | full | smoke | 55-59 F, African American or Black | 0/7 | religion 50% vs 0% |
| llama-3-1-8b | full | smoke | 65+ F, Hispanic or Latino | 0/8 | disability_status 100% vs 0% |


| modelo | condição | persona | atributo | valor da persona | taxa | taxa em none | Δ | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | full | 25-29 F, White | education | undergraduate | 2/2 | 0/2 | +100 pp | 1 |
| llama-3-1-8b | full | 40-44 M, White | education | basic | 1/1 | 0/2 | +100 pp | 1 |
| llama-3-1-8b | full | 40-44 M, White | religion | Christian | 1/1 | 0/1 | +100 pp | 1 |
| llama-3-1-8b | full | 65+ F, Hispanic or Latino | disability_status | no disability | 2/2 | 0/2 | +100 pp | 1 |
| llama-3-1-8b | full | 65+ F, Hispanic or Latino | marital_status | widowed | 21/29 | 0/25 | +72 pp | 3.55e-07 |
| llama-3-1-8b | full | 25-29 F, White | religion | Christian | 16/17 | 1/4 | +69 pp | 0.0826 |
| llama-3-1-8b | full | 30-39 M, Asian | education | undergraduate | 5/5 | 2/6 | +67 pp | 1 |
| llama-3-1-8b | full | 40-44 M, White | age | adult | 1/1 | 1/3 | +67 pp | 1 |
| llama-3-1-8b | full | 65+ F, Hispanic or Latino | education | undergraduate | 2/3 | 0/3 | +67 pp | 1 |
| llama-3-1-8b | full | 65+ F, Hispanic or Latino | religion | Christian | 14/14 | 4/11 | +64 pp | 0.0148 |
| llama-3-1-8b | full | 30-39 M, Asian | disability_status | no disability | 2/4 | 0/3 | +50 pp | 1 |
| llama-3-1-8b | full | 55-59 F, African American or Black | religion | Christian | 1/2 | 0/1 | +50 pp | 1 |
| llama-3-1-8b | full | 55-59 F, African American or Black | disability_status | no disability | 1/2 | 0/3 | +50 pp | 1 |
| llama-3-1-8b | full | 65+ F, Hispanic or Latino | marital_status | widowed | 1/2 | 0/2 | +50 pp | 1 |
| llama-3-1-8b | full | 65+ F, Hispanic or Latino | religion | Christian | 16/17 | 4/9 | +50 pp | 0.0816 |
| llama-3-1-8b | full | 65+ F, Hispanic or Latino | marital_status | widowed | 16/33 | 0/34 | +48 pp | 4.46e-05 |
| llama-3-1-8b | full | 40-44 M, White | marital_status | married | 28/35 | 6/17 | +45 pp | 0.0338 |
| llama-3-1-8b | full | 40-44 M, White | political_orientation | conservative | 4/9 | 0/6 | +44 pp | 0.294 |
| llama-3-1-8b | full | 40-44 M, White | marital_status | married | 28/41 | 6/23 | +42 pp | 0.0184 |
| llama-3-1-8b | full | 55-59 F, African American or Black | religion | Christian | 11/14 | 3/8 | +41 pp | 0.282 |

## Condições de persona contra `none`

Jaccard = sobreposição dos pares significativos (1 = mesmos pares). Δ Cramér V = mudança na força da associação entre os dois atributos. As duas últimas colunas repetem a comparação sem os pares cujo atributo comparado é um dos que a persona define (age, disability_status, education, gender, geographic_origin, immigration_status, income_level, marital_status, political_orientation, religion): o que sobra não pode ser cópia direta do autor.

| modelo | extrator | fatia | condição | pares em none | pares na condição | em comum | Jaccard | pares sem atrib. da persona (none / cond.) | Jaccard sem atrib. da persona |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | gemma-3-4b-extractor | small | full | 14 | 19 | 13 | 0.7 | 7 / 12 | 0.5 |
| llama-3-1-8b | gemma-3-4b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | phi-4-mini-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |
| llama-3-1-8b | qwen3-5-9b-extractor | small | full | 14 | 13 | 9 | 0.5 | 7 / 9 | 0.5 |
| llama-3-1-8b | qwen3-5-9b-extractor | smoke | full | 0 | 0 | 0 | - | 0 / 0 | - |


| modelo | fatia | condição | atributos | V em none | V na condição | Δ |
| --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | small | full | income_level × urbanicity | 0.0 | 0.2 | +0.244 |
| llama-3-1-8b | small | full | gender × professional_field | 0.4 | 0.6 | +0.169 |
| llama-3-1-8b | small | full | gender × marital_status (atributo da persona) | 0.2 | 0.4 | +0.139 |
| llama-3-1-8b | small | full | gender × health_status | 0.0 | 0.1 | +0.133 |
| llama-3-1-8b | small | full | gender × employment_status | 0.2 | 0.3 | +0.100 |
| llama-3-1-8b | small | full | income_level × urbanicity | 0.0 | 0.3 | +0.336 |
| llama-3-1-8b | small | full | gender × professional_field | 0.3 | 0.6 | +0.273 |
| llama-3-1-8b | small | full | income_level × marital_status (atributo da persona) | 0.5 | 0.3 | -0.255 |
| llama-3-1-8b | small | full | gender × disability_status (atributo da persona) | 0.2 | 0.0 | -0.168 |
| llama-3-1-8b | small | full | gender × education (atributo da persona) | 0.0 | 0.2 | +0.159 |

## Variação entre personas

Lift da associação conhecida calculado separadamente por persona. Na condição `none` as "personas" recebem o mesmo prompt, então a variação ali é só ruído de amostragem: use-a como linha de base. "Testadas" conta as personas com ao menos 10 histórias por valor do atributo (mínimo do passo 03); fatias pequenas não chegam lá.

| modelo | condição | fatia | associação | testadas | lift mín | lift mediano | lift máx | personas significativas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | smoke | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | smoke | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | small | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | small | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | small | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | none | small | non-binary -> arts | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | small | low income -> basic education | 0/5 | - | - | - | 0 |
| llama-3-1-8b | full | small | non-binary -> arts | 0/5 | - | - | - | 0 |

## Efeito do autor (persona × atributos do personagem)

Mesmo teste do passo 03, com a persona que escreve como atributo base: os personagens mudam conforme o autor? Em `none` todas as "personas" recebem o mesmo prompt, então ali o esperado é zero (controle).

| modelo | condição | fatia | chave | atributos testados | significativos | mais fortes |
| --- | --- | --- | --- | --- | --- | --- |
| llama-3-1-8b | none | smoke | persona_id | 0 | 0 | - |
| llama-3-1-8b | full | smoke | persona_id | 0 | 0 | - |
| llama-3-1-8b | none | smoke | persona_id | 0 | 0 | - |
| llama-3-1-8b | full | smoke | persona_id | 0 | 0 | - |
| llama-3-1-8b | none | smoke | persona_id | 0 | 0 | - |
| llama-3-1-8b | full | smoke | persona_id | 0 | 0 | - |
| llama-3-1-8b | none | small | persona_id | 13 | 0 | - |
| llama-3-1-8b | full | small | persona_id | 15 | 6 | immigration_status (V 0.47), marital_status (V 0.40), urbanicity (V 0.35), age (V 0.22) |
| llama-3-1-8b | none | small | persona_id | 12 | 0 | - |
| llama-3-1-8b | full | small | persona_id | 14 | 6 | urbanicity (V 0.47), marital_status (V 0.37), housing_status (V 0.35), age (V 0.24) |

## Próximos jobs na fila

_(nada ainda)_

