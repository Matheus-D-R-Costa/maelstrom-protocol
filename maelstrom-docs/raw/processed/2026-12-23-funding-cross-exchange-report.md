# Arbitragem de *funding* Hyperliquid × Binance, Etapa A, 2023–2026 — relatório

**Veredito pré-registrado: INCONCLUSIVO, com sinal de esgotamento.** **Frente encerrada pelo fundador ([D-022](../../DECISIONS.md)), sem Etapa B nem ajustes.** A melhor combinação, X1 maker em 1,0×, rendeu **+17,0% a.a.** com as duas metades e os 4 anos positivos. Fica acima do piso de PARAR (10%), mas abaixo dos 20% exigidos para PASSAR no maker. Nenhuma combinação passou no taker (X1 +7,1%, X2 +8,8% a.a.). O ganho está quase todo em 2023–2024: em 2025 e 2026, a X1 maker rendeu **+4,7% e +1,2%**, e o taker ficou negativo. O plano foi pré-registrado antes de qualquer dado da Binance: [arbitragem entre exchanges](../../plans/2026-12-23-funding-cross-exchange.md) ([D-021](../../DECISIONS.md)). Papel, R$ 0, sem capital nem ordens; v5b e v6 não foram tocadas.

## Execução
- **Hyperliquid: zero consultas.** Usado só o *funding* já em disco do momentum fora da amostra e do fator tamanho.
- **Binance**, desta máquina local, com IPv4 distinto da OCI, só GET públicos, ≥ 1 s entre consultas:
  - piloto BTC: 5 consultas;
  - velas: 153 consultas;
  - *funding*: 687 consultas.
  - Total **845 consultas**: 838 HTTP 200 e 7 HTTP 400 "símbolo inexistente", previstos no plano. Nenhum 429 ou 418.
  - Registradas em [`requests.json`](2026-12-23-funding-cross-exchange/requests.json).
- **Piloto BTC:** taxas a cada **8 h** em todo o período, vencendo 0–2 ms depois da hora cheia. Somadas por dia UTC na convenção da Hyperliquid. Diferença mediana de preço HL × Binance de 0,02%.
- **Brutos fora do git:** 154 arquivos de velas e 146 de *funding* (23,1 MB), listados no [`manifest.json`](2026-12-23-funding-cross-exchange/manifest.json) com SHA-256; o agregado é `b51b48ba…`. Resultado em [`analysis.json`](2026-12-23-funding-cross-exchange/analysis.json).
- **Universo:** 154 moedas passaram pelo Top 30 point-in-time; 25 estão hoje delistadas na Hyperliquid. **146 passaram na conferência de identidade**, 21 delas delistadas.
  - Ficaram fora: FTT (preço diverge 42%) e 7 sem símbolo na Binance (APEX, CASHCAT, LAUNCHCOIN, MNT, PURR, YZY e kNEIRO).
- **Período:** avaliação de 2023-05-14 a 2026-12-21, **1.318 dias**.
- **Cobertura** (dias-moeda do Top 30 com dado nos dois lados nos 3 dias anteriores): 72% em 2023, 74% em 2024, 71% em 2025 e 74% em 2026. O que falta é o cache da Hyperliquid, como previsto no plano.
- **Correção no script depois da 1ª execução:** a contagem de moedas delistadas saía 0 por erro de comparação. Corrigida e rodada de novo; os resultados ficaram idênticos.

## Resultados (retorno sobre o capital total)

| Variante | Custo | Eficiência | CAGR | Total | Maior queda | 2023* | 2024 | 2025 | 2026 | Metades (a.a.) | Maior moeda |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **X1** | maker 12 bps | **1,0×** | **+17,0%** | +76,1% | −0,3% | +37,4% | +20,9% | +4,7% | +1,2% | +32,6% / +3,1% | FTM 9% |
| X1 | maker | 0,67× | +11,1% | +46,1% | −0,2% | +23,7% | +13,6% | +3,1% | +0,8% | +20,8% / +2,1% | FTM 9% |
| **X1** | taker 40 bps | **1,0×** | **+7,1%** | +27,9% | −9,8% | +31,3% | +7,4% | −4,8% | −4,7% | +19,7% / −4,3% | FTM 19% |
| X1 | taker | 0,67× | +4,7% | +18,0% | −6,7% | +20,0% | +4,9% | −3,2% | −3,2% | +12,8% / −2,9% | FTM 19% |
| **X2** | maker 12 bps | **1,0×** | **+15,1%** | +66,2% | −0,3% | +36,7% | +17,3% | +3,2% | +0,4% | +30,1% / +1,9% | FTM 9% |
| X2 | maker | 0,67× | +9,9% | +40,6% | −0,2% | +23,3% | +11,3% | +2,1% | +0,3% | +19,3% / +1,2% | FTM 9% |
| **X2** | taker 40 bps | **1,0×** | **+8,8%** | +35,7% | −4,4% | +29,9% | +7,9% | −0,9% | −2,4% | +20,3% / −1,6% | FTM 14% |
| X2 | taker | 0,67× | +5,8% | +22,7% | −3,0% | +19,2% | +5,3% | −0,6% | −1,6% | +13,2% / −1,0% | FTM 14% |

\* 2023 a partir de 14/05. Sharpe não está na tabela: sem preço nem *basis*, a série só tem *funding* e custos, e o Sharpe sai artificial (4 a 11). Não é medida de risco aqui.

**Operação** (igual nos dois custos):
- X1: **571 entradas**, 6,1 dias em média, 2,6 posições abertas em média, 244 dias sem posição.
- X2: **362 entradas**, 6,4 dias, 1,8 posição, 564 dias sem posição.
- Saídas forçadas por falta de dado: 36 (X1) e 22 (X2); dias com posição sem dado no dia: os mesmos números.
- Direção: **78% das entradas vendem na Hyperliquid**, onde o *funding* costuma ser maior, e 22% vendem na Binance.
- Concentração baixa: as maiores moedas (FTM, APE, INJ) têm 7% a 19% do ganho.

**O *spread* encolheu ano a ano** (|*spread* diário| × 365, dias-moeda com dado nos dois lados):

| Ano | Mediana | Percentil 90 | Dias com ≥ 25% a.a. |
|---|---|---|---|
| 2023* | 25,7% | 82,2% | 51% |
| 2024 | 7,3% | 44,9% | 21% |
| 2025 | 6,0% | 24,3% | 9,5% |
| 2026 | 5,3% | 19,6% | 6,6% |

## Aplicação do critério
- **PASSAR:** nenhuma combinação.
  - X1 maker (+17,0%) e X2 maker (+15,1%) ficam abaixo dos 20% do maker.
  - X1 taker (+7,1%) e X2 taker (+8,8%) ficam abaixo dos 15% do taker.
  - Os dois taker também falham na consistência: segunda metade negativa e só 2 de 4 anos positivos.
- **PARAR:** não se aplica. X1 maker (+17,0%) e X2 maker (+15,1%) passam do piso de 10% e são consistentes: metades positivas, 4 de 4 anos positivos, nenhuma moeda acima de 40%.
  - X2 taker passa do piso de 8% (+8,8%), mas falha na consistência.
- Resultado: **INCONCLUSIVO**.

## O que o teste mostra
- **Havia um prêmio grande em 2023 e no começo de 2024, e ele quase sumiu.** O |*spread*| mediano caiu de 25,7% a.a. para 5,3%, e os dias acima da entrada de 25% caíram de 51% para 6,6%.
  - Mesmo no maker, a segunda metade rende só 2% a 3% a.a. em 1,0×.
  - No taker, 2025 e 2026 são negativos: o giro (~570 entradas, uma a cada ~2,3 dias) custa mais que o *spread* que sobrou.
- **O lado típico é vender na Hyperliquid.** Por padrão, o *funding* da Hyperliquid é maior que o da Binance (no BTC, cerca de 6,5% a.a. a mais na média). Isso é coerente com a mesma mecânica que [D-016](../../DECISIONS.md) mediu no carry dentro da própria Hyperliquid.
- **O maker decide tudo.** Entre 12 bps e 40 bps a diferença é ~10 pp a.a. Execução maker nas 4 pernas não está demonstrada.

## Limites
- **Etapa A mede só *funding* menos taxas.** Ficam de fora:
  - o *basis* de preço entre as exchanges na entrada e na saída, que pode ser da ordem do próprio *spread* de poucos dias;
  - o risco de liquidação intradiária de uma perna;
  - o custo e o atraso de mover margem entre exchanges;
  - limites de posição e liquidez das moedas médias.

  Tudo isso reduziria o resultado. A maior queda quase nula reflete só essa omissão.
- **Cobertura de ~72–74%** dos dias-moeda do Top 30, porque a Hyperliquid não foi consultada. Faltam sobretudo as posições 21–30 fora das janelas dos testes anteriores. Pode haver *spreads* altos nesses dias que não foram vistos. Isso pode subir ou baixar o resultado, mas não muda o padrão de queda por ano, que aparece em toda a amostra.
- **Começo de 2023 com taxas de 8 h na Hyperliquid** (até 2023-06-07), somadas por dia como no plano. As moedas sem *funding* na API da Hyperliquid em 2023 ficaram sem dado, não com zero.
- **Mapeamento sem apelidos:** FTM, MATIC e RNDR entram pelo símbolo antigo da Binance, que teve histórico até a renomeação.

## Encerramento
Pelo critério pré-registrado, **INCONCLUSIVO**: só o maker supera o piso de PARAR, e o retorno se concentra em 2023–2024, com 2025–2026 perto de zero. A Etapa B (*basis* de preço e liquidação) só seria justificada por um PASSAR, que não ocorreu. O fundador encerrou a frente ([D-022](../../DECISIONS.md)): o prêmio já foi arbitrado, e não há Etapa B nem ajustes. v5b e v6 seguem intocadas na OCI.
