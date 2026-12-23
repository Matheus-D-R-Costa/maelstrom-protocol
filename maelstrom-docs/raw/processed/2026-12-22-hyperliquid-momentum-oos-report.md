# Momentum fora da amostra 2023–2026, universo point-in-time — relatório (Hyperliquid)

**Veredito oficial: PARAR.** As mesmas M1 e M2 que passaram em 192 dias dos 10 perps de hoje ([relatório anterior](2026-12-22-hyperliquid-momentum-report.md)) não se sustentam de 2023 a 2026 num universo escolhido na data. No custo base do Top 10: M1 −5,7% a.a. e M2 +1,1% a.a., ambas abaixo do piso de 8%. O Top 20 (diagnóstico) é pior. Plano pré-registrado: [momentum fora da amostra](../../plans/2026-12-22-hyperliquid-momentum-oos.md), autorizado por [D-017](../../DECISIONS.md). Papel, R$ 0, sem capital nem ordens; v5b e v6 não foram tocadas.

## Coleta
Desta máquina local (IPv4 distinto da OCI, conferido antes), só POST `/info` gratuito, teto de 600 de peso por minuto, parada no primeiro erro. Todas as respostas foram HTTP 200, sem nenhum 429.

| Etapa | Consultas | Peso | Resultado |
|---|---|---|---|
| `meta` | 1 | 20 | 235 perps, 58 delistados |
| Velas diárias (piloto BTC + MATIC) | 2 | 144 | delistada devolve histórico |
| Velas diárias (restante) | 233 | 15.250 | 235 de 235 moedas com velas |
| *Funding* Top 10 (oficial) | 762 | 31.529 | 76 moedas, sem dia faltante |
| *Funding* complemento Top 20 (diagnóstico) | 929 | 34.897 | 120 moedas, sem dia faltante |

- **Viés de sobrevivência:** as 58 delistadas devolveram velas, então o universo point-in-time inclui moedas que depois morreram (ex.: FTT, MATIC).
- **Dados brutos fora do git** por decisão do fundador: `candles/` (235 arquivos) e `funding/` (120 arquivos), 27,2 MB, rastreados em [`manifest.json`](2026-12-22-hyperliquid-momentum-oos/manifest.json) com SHA-256 por arquivo (agregado `19d44eb4…`). Geração por `python3 -m tools.hyperliquid.momentum_oos manifest`.
- Script `tools/hyperliquid/momentum_oos.py`, commitado com testes antes da coleta; a simulação reusa `tools/hyperliquid/momentum.py` sem mudança de regra.

## Universo
Top 10 diário por volume em dólar dos 30 dias anteriores (Σ fechamento × volume), só moedas com 30 dias completos. Primeiro dia com 10 elegíveis: 2023-01-30. Avaliação de 2023-01-30 a 2026-12-21, **1.421 dias**. Passaram pelo Top 10 76 moedas; pelo Top 20, 120.

## Resultado oficial — Top 10

| Estratégia | Custo | CAGR | Total | Sharpe | Maior queda | 2023* | 2024 | 2025 | 2026 | Metades | Comprada / vendida (pp) | Giro |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **M1** | base | **−5,7%** | −20,4% | 0,07 | −59,7% | −24,3% | −12,6% | −24,0% | +58,3% | −21,3% / +13,0% | +44,6 / +43,7 | 392× |
| M1 | pess | −33,8% | −79,9% | −0,77 | −86,8% | −48,3% | −37,5% | −45,5% | +14,1% | −45,9% / −19,0% | | |
| M1 | maker (diag.) | +9,2% | +40,7% | 0,42 | −45,8% | −11,3% | +0,4% | −12,8% | +81,2% | −8,1% / +29,6% | | |
| **M2** | base | **+1,1%** | +4,2% | 0,20 | −41,2% | +10,0% | +6,1% | −5,9% | −5,0% | +7,0% / −4,6% | +89,5 / +4,9 | 340× |
| M2 | pess | −25,7% | −68,6% | −0,67 | −71,0% | −17,3% | −23,1% | −29,2% | −30,2% | −22,0% / −29,3% | | |
| M2 | maker (diag.) | +14,8% | +71,0% | 0,57 | −35,9% | +23,7% | +21,1% | +5,8% | +7,8% | +22,0% / +8,0% | | |
| BTC comprar e segurar | base | −18,4% | −54,7% | 0,10 | −91,0% | +72,7% | +88,1% | −23,1% | −81,8% | +81,3% / −63,2% | | 1× |
| Cesta igual PIT | base | −18,5% | −54,9% | 0,12 | −76,6% | +20,7% | +9,1% | −49,5% | −32,2% | +14,1% / −41,8% | | 55× |

\* 2023 a partir de 30/01. As contribuições por ponta são pontos percentuais somados com *funding* e antes dos custos de negociação, por isso iguais nos três cenários.

**Aplicação do critério:** M1 base CAGR −5,7% < 8% e negativa em 3 de 4 anos → falha. M2 base CAGR +1,1% < 8% → falha. As duas falham → **PARAR**.

## Diagnóstico — Top 20

| Estratégia | Custo | CAGR | Total | Sharpe | Maior queda | 2023* | 2024 | 2025 | 2026 | Comprada / vendida (pp) | Giro |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | base | −13,1% | −42,1% | −0,14 | −67,1% | −29,9% | −21,7% | −23,8% | +38,3% | +11,0 / +44,3 | 397× |
| M1 | pess | −39,3% | −85,7% | −1,02 | −89,7% | −51,3% | −44,9% | −44,9% | −3,3% | | |
| M2 | base | −26,1% | −69,3% | −0,59 | −77,1% | −34,7% | −43,5% | +8,9% | −23,5% | −22,6 / +14,4 | 413× |
| M2 | pess | −49,2% | −92,8% | −1,56 | −93,2% | −53,7% | −62,0% | −24,1% | −46,3% | | |
| BTC comprar e segurar | base | −18,0% | −53,8% | 0,11 | −90,9% | +73,6% | +87,7% | −23,1% | −81,6% | | 1× |
| Cesta igual PIT | base | −31,9% | −77,6% | −0,12 | −90,0% | +28,1% | +0,1% | −71,5% | −38,8% | | 54× |

Não há cenário maker no Top 20 (fora do pré-registro).

## Ponta vendida (pedido do fundador)
- **Top 10, M2:** a vendida rende +4,9 pp em 4 anos, praticamente zero; todo o sinal da M2 vem da comprada (+89,5 pp).
- **Top 20, M2:** inverte. A vendida rende +14,4 pp e a comprada perde −22,6 pp. Ao abrir o universo para as posições 11–20, comprar as "mais fortes" passa a incluir moedas médias que sobem e devolvem (piores contribuições por moeda, já líquidas de custos e somando as duas pontas: FTT −18,2, WIF −18,1, LDO −17,1, DYDX −16,3, ENA −14,4 pp). Melhores: SUI +28,0, XRP +20,4, PENGU +17,4, ZEC +16,2, NEAR +13,0.
- **Top 20, M1:** a vendida carrega o resultado (+44,3 pp contra +11,0 pp da comprada), de novo antes dos custos, que sozinhos somam perto de 77 pp no cenário base.
- Leitura: a vendida em moedas médias e fracas tem algum valor bruto no universo mais largo, mas pequeno frente ao custo de giro de ~400× em 4 anos. Nenhuma conclusão sobre uma estratégia só vendida foi testada aqui.

## O que explica
- **Giro come o sinal.** 340× a 413× o patrimônio em 4 anos custam de ~66 a ~80 pp no cenário base, mais do que o ganho bruto de qualquer ponta.
- **O resultado de 192 dias era viés de seleção.** Nos 192 dias até 2026-12-21, a M2 nas 10 moedas de hoje ganhou +29,3%; no universo point-in-time, o ano de 2026 inteiro fechou em −5,0%.
- **Sinal bruto fraco, mas real só na M2 Top 10:** com custo maker, positiva nos 4 anos (+71% total contra −55% do BTC), porém Sharpe 0,57 e CAGR 14,8%, abaixo dos limites mesmo neste cenário de diagnóstico.

## Limites
- Volume da vela é só o da Hyperliquid; fechamento diário, sem *stops* nem caminho intradiário.
- BTC comprar e segurar: 161 dias (Top 10) e 46 dias (Top 20) sem *funding* coletado contaram como zero, porque BTC esteve fora do universo nesses dias. Não afeta M1 nem M2.
- Custo maker é hipótese de diagnóstico: execução maker de rebalanceamentos diários não foi demonstrada.

## Próximo passo
Nenhum ajuste foi rodado. Um teste de momentum lento (lookback maior, menor giro) só será pré-registrado se o fundador decidir, sobre os dados já coletados, sem busca em grade.

## Correção posterior (2026-12-23)
Ao preparar o teste do fator tamanho, verificou-se que **a API só tem *funding* a partir de 2023-05-12**. De 2023-01-30 (início desta avaliação) a 2023-05-11, cerca de 101 dias, o *funding* das posições contou como **zero**, embora a coleta tivesse marcado esses dias como cobertos. Por isso a contagem de "dias sem *funding*" saiu zero aqui. Além disso, faltou a taxa da última hora no último dia de cada intervalo baixado (corrigido no coletor).
- **Efeito estimado:** com o *funding* médio coletado (+0,027%/dia), 101 dias valem cerca de 2,7 pp sobre exposição bruta 1,0. No extremo de usar o percentil 90 do valor absoluto (0,166%/dia) todo dia a favor, seriam ~17 pp.
- **O veredito não muda.** Mesmo nesse extremo, nenhum CAGR no custo base alcançaria o piso: o maior chegaria perto de 10% a.a., contra pisos de 8% (fora da amostra, só para PARAR; M2 iria a ~5%) e de 15–20% (momentum lento).
