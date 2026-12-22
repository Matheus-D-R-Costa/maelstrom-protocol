# Carry de funding delta-neutro: teste kill-fast offline (Hyperliquid)

**Veredito pré-registrado: PARAR.** Nenhuma combinação no custo maker passou de 8% a.a. líquido sobre o capital total. A melhor foi a rotação F2 nas 10 moedas: 5,9% a.a. com eficiência de 0,67× (4,5% com 0,50×). No Core 4, a melhor foi o F0 sempre ligado: 5,0% a.a. com 0,67× (3,7% com 0,50×). Mesmo sobre o nocional, sem descontar a eficiência de capital, o máximo foi 8,9% a.a.

- **Execução:** 2026-12-22, 100% offline, com **zero consultas à API**. Usou os `data-*.json` da [etapa A do Bloco 2](2026-12-22-hyperliquid-bloco2-stage-a/). A OCI não foi tocada.
- **Regras:** fixadas antes no [plano](../../plans/2026-12-22-hyperliquid-funding-carry.md), no commit `94b1a9c`.
- **Emenda ao F1:** registrada e commitada antes da rodada (`ad6e018`). A entrada também exige média de 24 h > 0, para evitar o vaivém encontrado num teste sintético.
- **Script:** `tools/hyperliquid/funding_carry.py`, com 5 testes. Resultado completo em [analysis.json](2026-12-22-hyperliquid-funding-carry/analysis.json).

## Janela e dados
- **Período:** de 2026-05-31 09:00 a 2026-12-22 17:00 UTC, 4.928 horas, depois de 72 h de aquecimento.
- **Lacuna:** cada moeda tem 1 hora sem registro, a última hora da grade, que ainda não tinha sido liquidada na coleta. Conta como 0.
- **Funding médio anualizado na janela:** NEAR +11,6%, HYPE +10,7%, ZEC +9,0%, BTC +8,0%, ONDO +7,4%, ETH +7,2%, XRP +5,3%, SOL +4,8%, WLD +1,4%, INIT **−102,5%**.

## Universos (retorno líquido anualizado sobre o capital total)
- Na tabela, "Metades" é o resultado de cada metade da janela com eficiência 0,67×.
- "Maior moeda" é a fatia do ganho explicada pela moeda que mais contribuiu.
- Custos: maker 11 bps e taker 38 bps por ida e volta completa (4 pernas).

| Universo | Variante | Custo | Sobre o nocional | Capital 0,50× | Capital 0,67× | Metades (0,67×) | Maior moeda | Aberturas |
|---|---|---|---|---|---|---|---|---|
| Core 4 | F0 sempre ligado | maker | +7,5% | +3,7% | **+5,0%** | +5,1 / +4,9 | 35% | 4 |
| Core 4 | F0 sempre ligado | taker | +7,0% | +3,5% | +4,7% | +4,7 / +4,6 | 36% | 4 |
| Core 4 | F1 liga/desliga | maker | +4,7% | +2,4% | +3,2% | +3,7 / +2,7 | 38% | 25 |
| Core 4 | F1 liga/desliga | taker | +1,7% | +0,9% | +1,2% | +1,7 / +0,7 | 42% | 25 |
| Core 4 | F2 rotação top-3 | maker | +7,0% | +3,5% | +4,7% | +4,6 / +4,7 | 49% | 10 |
| Core 4 | F2 rotação top-3 | taker | +5,4% | +2,7% | +3,6% | +3,3 / +3,9 | 61% | 10 |
| 10 moedas | F0 sempre ligado | maker | −3,9% | −2,0% | −2,6% | +5,1 / −10,3 | — | 10 |
| 10 moedas | F0 sempre ligado | taker | −4,4% | −2,2% | −2,9% | +4,8 / −10,6 | — | 10 |
| 10 moedas | F1 liga/desliga | maker | +5,5% | +2,7% | +3,6% | +4,1 / +3,2 | 17% | 63 |
| 10 moedas | F1 liga/desliga | taker | +2,4% | +1,2% | +1,6% | +2,0 / +1,3 | 29% | 63 |
| 10 moedas | F2 rotação top-3 | maker | +8,9% | +4,5% | **+5,9%** | +6,4 / +5,5 | 37% | 14 |
| 10 moedas | F2 rotação top-3 | taker | +6,9% | +3,5% | +4,6% | +5,1 / +4,1 | 48% | 12 |

## Por moeda (custo maker; sobre o capital total com 0,67×, entre parênteses com 0,50×)

| Moeda | F0 sempre ligado | F1 liga/desliga | F0 por metade (0,67×) |
|---|---|---|---|
| NEAR | +7,6% (+5,7%) | +6,1% (+4,6%) | +8,4 / +6,8 |
| HYPE | +7,0% (+5,2%) | +4,8% (+3,6%) | +7,4 / +6,5 |
| ZEC | +5,9% (+4,4%) | +6,3% (+4,7%) | +4,7 / +7,1 |
| BTC | +5,2% (+3,9%) | +3,4% (+2,5%) | +5,2 / +5,2 |
| ONDO | +4,8% (+3,6%) | +4,1% (+3,1%) | +6,6 / +3,0 |
| ETH | +4,7% (+3,5%) | +2,6% (+2,0%) | +4,9 / +4,5 |
| XRP | +3,4% (+2,5%) | +2,1% (+1,6%) | +3,1 / +3,6 |
| SOL | +3,1% (+2,3%) | +1,8% (+1,3%) | +2,7 / +3,5 |
| WLD | +0,8% (+0,6%) | +2,7% (+2,0%) | +4,3 / −2,7 |
| INIT | −68,5% (−51,4%) | +2,4% (+1,8%) | +3,8 / −140,7 |

No custo taker, o F0 por moeda cai cerca de 0,3 ponto a.a. e o F1 cai 1,5 a 4 pontos, porque gira mais.

## Leitura
- **O carry é positivo, mas pequeno.** O funding médio das moedas principais ficou entre +5% e +11% a.a. sobre o nocional. Como só metade a dois terços do capital vira nocional, sobram 3% a 7% a.a. sobre o capital total, abaixo do piso de 8% do plano e longe dos 12% do PASSAR.
- **O custo de giro não é o problema.** No F0, a diferença entre maker e taker é de ~0,3 ponto a.a. O limite está no próprio nível do funding.
- **Ligar e desligar pela média passada (F1) piorou o Core 4.** As saídas custam giro e perdem horas positivas logo depois. Só ajudou onde o funding virou fortemente negativo (INIT, WLD).
- **A rotação (F2) foi a melhor nas 10 moedas**, porque evitou o INIT. Mesmo assim, ficou em 5,9% a.a.
- **O "sempre ligado" nas 10 moedas mostra o risco de cauda:** o INIT teve funding médio de −102% a.a. e levou o universo para −2,6% a.a., com −10,3% na segunda metade.

## Limites
- **Só o preço do perp:** o *spread* e o *basis* entre spot e perp na entrada e na saída e a profundidade do spot não foram simulados. Todos jogariam o resultado para baixo.
- **Margem e liquidação:** o risco de chamada de margem ou liquidação da perna vendida em alta forte, sobretudo a 2×, não foi simulado.
- **Nocional constante:** o custo de reequilibrar as pernas não foi simulado.
- **Período curto:** cerca de 7 meses, majoritariamente de queda, e com as 10 moedas mais negociadas hoje (viés de sobrevivência). Em mercado de alta o funding costuma ser maior, mas esta janela não mede isso.
