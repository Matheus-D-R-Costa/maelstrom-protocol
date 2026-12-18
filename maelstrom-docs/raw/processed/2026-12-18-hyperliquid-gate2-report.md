# Gate 2 Hyperliquid — teste fora da amostra (dias 16–30)

## Veredito

**PARAR.** Com o critério pré-registrado no código, nenhum dos dois portfólios (Top 5, Top 10) teve retorno líquido positivo nos dias 16–30, nem no cenário base nem no pessimista, e nenhum superou o buy-and-hold de ETH. **Resultado negativo, não liberação de capital.** Não houve capital, chave, ordem, API paga, bot ou coleta contínua; D-007/D-009 permanecem intactos.

Mesmo um Gate 2 positivo não liberaria capital: o próximo passo obrigatório seria *forward shadow* gratuito ao vivo, para eliminar o viés do leaderboard.

## Gate 1 corrigido

A v2 confundiu **cobertura completa da API** (`complete_query`, sem truncamento de 2.000 fills) com **atividade nos 30 dias** (`observed_span_days >= 29`). Um swing trader paciente pode ter histórico 100% completo e operar poucos dias. Exemplo: `0x04c4888e…`, 205 fills, hold mediano ~12,9 dias, reprovada só por `observed_span_days = 18,6`.

Com o critério correto, o Gate 1 passa: **41/50 contas** com consulta completa dos 30 dias e ≥ 1 fill perp (meta ≥ 30); 28 contas passando nos filtros estruturais segundo o Gate 1 (meta ≥ 10); `candleSnapshot` 15m e `fundingHistory` cobrem os 30 dias, 0 429, R$ 0. **Veredito do Gate 1: PASSAR, com a ressalva de viés de seleção do leaderboard** (fotografia atual, sobrevivência, possíveis vaults). A correção foi aplicada em [relatório v2](2026-12-18-hyperliquid-gate1-report-v2.md).

## Protocolo (pré-registrado em [gate2_backtest.py](../../../tools/hyperliquid/gate2_backtest.py))

- **Janelas UTC** (fixadas na coleta): início 2026-11-18T17:31:50; split 2026-12-03T17:31:50; fim 2026-12-18T17:31:50. Seleção usa só fills com `time < split`; `monthPnl` do leaderboard ignorado.
- **Universo:** as 41 contas completas, refeitas do zero (`userFillsByTime`, 46 chamadas, 41/41 completas). Perp = exclui `@…`, `…/…` e `#…` (mercados de resultado, sem candle/funding perp; correção de higiene aplicada **antes** de qualquer backtest, com recoleta de mercado).
- **Filtros (dias 1–15):** não-HFT (>200 fills/dia ou hold mediano <30 min), não-martingale, não-hedger, hold mediano ≥ 30 min. Resultado: 6 contas sem fills perp na janela de seleção, 4 HFT, 6 sem fechamento observável ou com hold < 30 min, **25 aprovadas** (o "pool").
- **Ranking:** PnL líquido realizado (`closedPnl − fee`) ÷ max(drawdown da curva realizada, 0,1% do volume). Elegível: PnL > 0 e ≥ 5 posições fechadas. **Só 5 contas ficaram elegíveis**, logo **Top 10 = Top 5** (as 5 mesmas; uma, `0x362a04`, não abriu nenhuma posição nova nos dias 16–30). Na prática, 4 traders geram sinal.
- **Sinais:** só a **abertura** de posições novas (flat → posição) nos dias 16–30; posições abertas antes do split e adições são ignoradas. Pool: 207 sinais; Top 5: 39 sinais (32 executados, 7 barrados pelo teto de 4 posições).
- **Seguidor:** banca US$ 100, margem fixa US$ 20 (notional US$ 20 a 1x, US$ 40 a 2x), máx. 4 posições, stop próprio −10% no preço (checado em candles 15m, incluindo o candle de entrada e o de saída inteiros: conservador), alavancagem do alvo nunca copiada.
- **Base:** preço do fill do alvo ± 15 bps/lado + taker 4,5 bps/lado (= 39 bps round-trip) + funding real. **Pessimista:** pior entre o pior preço do candle 15m seguinte e ±50 bps/lado, + taker + funding. Liquidação isolada checada (margem de manutenção 5%).
- **Saídas:** espelhar o fechamento do alvo (primária) vs. 4 h vs. 24 h. Saída por tempo usa a abertura do candle que contém o instante (aproximação de 15m).
- **Critério:** PASSAR só se Top 5 **e** Top 10, no cenário primário (1x, espelhado), tiverem retorno > 0 em base e pessimista, superarem o melhor buy-and-hold (BTC/ETH), a mediana de 200 sorteios aleatórios do pool e o pool inteiro, com ≥ 20 trades.
- **Congelamento:** SHA-256 do simulador antes da execução: `118386b317bb53d87725f50ba45f44d2600c036113b247492725fc82f4434df3`; `fills.json.gz` `e72b1902…`; `market.json.gz` `21bac51a…`. 17 testes unitários passando.

## Resultado primário (1x, saída espelhada, banca US$ 100)

| Carteira | Base US$ (%) | Pessimista US$ | Trades (base) | Drawdown máx. (base) | Liquidações | Stops |
|---|---:|---:|---:|---:|---:|---:|
| Top 5 = Top 10 | **−7,78 (−7,8%)** | −14,28 | 32 | 9,7% | 0 | 4 |
| Pool de 25 contas filtradas | −13,58 (−13,6%) | −24,66 | 68 | 18,1% | 0 | 10 |
| Aleatório 5 (mediana; p5–p95) | −6,00 (−12,7 a +1,4) | −15,14 | — | — | — | — |
| Aleatório 10 (mediana; p5–p95) | −9,04 (−16,8 a −0,8) | −22,25 | — | — | — | — |
| Buy-and-hold BTC | −15,19 | −15,78 | 1 | — | 0 | — |
| Buy-and-hold ETH | −7,32 | −7,97 | 1 | — | 0 | — |

Contexto: o período foi de forte queda (BTC −15%). O Top 5 perdeu menos que o BTC e o pool, mas **não superou** o ETH nem a mediana aleatória de 5. Taxas pagas no Top 5 (base): US$ 0,58; funding líquido −US$ 0,07; taxa de acerto 34%.

Concentração (Top 5, base): 4 traders; um trader responde por 69% dos trades; 15 ativos, BTC o maior com 31% dos trades. PnL por trader: `0x9155ed…` −5,01; `0xcbcfb5…` −1,68; `0xe1059d…` −0,81; `0xbce1e6…` −0,27. Nenhum trader foi positivo para o seguidor.

## Todos os cenários (retorno líquido US$; Top 5 = Top 10)

| Cenário | Top 5/10 | Pool | Aleat. 5 (med.) | Aleat. 10 (med.) | BTC | ETH |
|---|---:|---:|---:|---:|---:|---:|
| base 1x espelhado | −7,78 | −13,58 | −6,00 | −9,04 | −15,19 | −7,32 |
| base 1x 4 h | −4,82 | −15,60 | −3,97 | −8,58 | −15,19 | −7,32 |
| base 1x 24 h | −9,80 | −6,49 | −4,79 | −6,30 | −15,19 | −7,32 |
| base 2x espelhado | −15,56 | −20,97 | −12,40 | −18,89 | −15,19 | −7,32 |
| base 2x 4 h | −9,63 | −30,83 | −7,93 | −17,22 | −15,19 | −7,32 |
| base 2x 24 h | −20,39 | −28,82 | −10,71 | −16,15 | −15,19 | −7,32 |
| pess. 1x espelhado | −14,28 | −24,66 | −15,14 | −22,25 | −15,78 | −7,97 |
| pess. 1x 4 h | −13,60 | −54,01 | −14,59 | −30,98 | −15,78 | −7,97 |
| pess. 1x 24 h | −16,00 | −20,82 | −14,58 | −18,84 | −15,78 | −7,97 |
| pess. 2x espelhado | −26,96 | −47,26 | −29,49 | −39,73 | −15,78 | −7,97 |
| pess. 2x 4 h | −27,20 | −75,95 | −28,65 | −53,90 | −15,78 | −7,97 |
| pess. 2x 24 h | −30,23 | −46,50 | −28,92 | −36,04 | −15,78 | −7,97 |

Nenhuma das 12 combinações do Top 5/10 é positiva; 0 liquidações em todas. Detalhes por trade em `2026-12-18-hyperliquid-gate2/results.json`.

## Diagnóstico post-hoc (fora do veredito)

Rodado depois de ver o resultado, portanto exploratório e **não usado para o veredito** (`2026-12-18-hyperliquid-gate2/sensitivity-posthoc.json`, script `sensitivity_posthoc.py`):

- **Mínimo de 2 ciclos em vez de 5** (7 elegíveis, Top 10 passa a diferir do Top 5): Top 5 base −4,66 (18 trades), Top 10 base −9,07 (33 trades); ainda negativos e sem superar a mediana aleatória.
- **Custos zerados no cenário base** (sem atraso e sem taxa): Top 5 base −5,40, pool −7,60. Ou seja, **custos não explicam sozinhos a perda**; entradas copiadas, stop de −10%, teto de 4 posições e o regime de queda também pesam. Não testei qual desses fatores domina.
- **O PnL do próprio alvo nos dias 16–30 foi positivo para alguns** (ex.: +US$ 86,9 mil em uma conta do Top 5; −US$ 2,7 mil em outra), mas com posição e alavancagem próprias. Copiar só a entrada com tamanho fixo não reproduz isso.

## Limitações

- **15 dias** de avaliação, **4 traders ativos** no Top 5 e 32 trades: amostra pequena e um único regime (queda). Não distingue habilidade de sorte, nem em um sentido nem em outro. "Todos os cenários negativos" é informativo; "o método nunca funciona" não é.
- Viés de seleção do leaderboard e universo não point-in-time (as 41 contas vêm de uma amostra de contas em destaque).
- Hold e martingale/hedger são proxies por fills; funding usa nocional de entrada; candles 15m sem ordem intra-candle (stop inclui o candle inteiro, conservador); saída por tempo usa abertura do candle.
- Ranking elegível exigiu ≥ 5 ciclos fechados em 15 dias, o que **exclui swing traders de baixa frequência**, justamente o perfil que motivou a correção do Gate 1. Isso restringiu o Top 10 a 5 contas e é uma limitação do protocolo, não um achado sobre swing traders.
- Nenhuma execução real: sem latência de rede real, sem impacto de mercado, sem rejeição de ordens.

## Próximo passo

Parar o ramo de backtest histórico: o critério pré-registrado não foi atingido. Se o fundador quiser continuar, o passo coerente com o plano é um *forward shadow* gratuito ao vivo com watchlist congelada hoje (14–30 dias, sem dinheiro), que também elimina o viés do leaderboard. Isso não está autorizado por este relatório e eventual reabertura formal de D-007 exige pedido explícito separado.

## Evidência

- Simulador e testes: [gate2_backtest.py](../../../tools/hyperliquid/gate2_backtest.py) e [test_gate2_backtest.py](../../../tools/hyperliquid/test_gate2_backtest.py).
- Dados e resultados: [fills](2026-12-18-hyperliquid-gate2/fills.json.gz), [mercado](2026-12-18-hyperliquid-gate2/market.json.gz) (47 ativos, 141 chamadas, 0 erros, 0 429), [resultados](2026-12-18-hyperliquid-gate2/results.json), [meta e chamadas](2026-12-18-hyperliquid-gate2/meta.json), [diagnóstico post-hoc](2026-12-18-hyperliquid-gate2/sensitivity-posthoc.json).
- Protocolo: [plano Gate 1/2](../../plans/2026-12-18-hyperliquid-gate1.md).
