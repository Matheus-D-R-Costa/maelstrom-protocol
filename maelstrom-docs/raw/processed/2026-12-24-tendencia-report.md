# Relatório: tendência diversificada fora de cripto (D-030) — PARAR

**Data:** 2026-12-24. **Regra:** [plano](../../plans/2026-12-24-tendencia-diversificada.md) aprovado pelo fundador; script, testes e custos commitados antes de rodar (`c454f61`, `41b7658`). **Coleta:** 130 consultas gratuitas de *funding* desta máquina (o teto), sem erro. v5b e v6 intocadas.

## Resultado principal (jan/1991 a mar/2024, 399 meses)

| # | Critério | Exigido | Obtido | |
|---|---|---|---|---|
| 1 | Sharpe acima do caixa | ≥ 0,40, IC acima de zero | **0,01** (IC −0,33 a 0,35) | falha |
| 2 | Ganho acima do caixa em cada período | positivo nos três | +2,1% a.a. (1991–2007), −1,8% (2008–2024), −2,2% (últimos 10 anos) | falha |
| 3 | Contra o SG Trend, desde 2000 | Sharpe maior | −0,01 contra **0,37** | falha |
| 4 | Risco | queda ≤ 25%, fatia ≤ 35% | queda de **47%**; um só mercado (iene) ganhou mais que a carteira toda | falha |

Trava do DBMF, 2020–2023: regra −10,2%, DBMF +25,7%. **Veredito: PARAR.**

**Conferência do código:** correlação de 0,64 com o fator da AQR (mínimo de 0,5) e de 0,54 com o SG Trend.

## Retorno com e sem juro no caixa

| | Retorno ao ano | Queda máxima |
|---|---|---|
| 70% em T-bill (principal) | 2,0% | −47% |
| **0% de juro, tudo em USDC parado (descritivo)** | **0,3%** | −53% |
| Só T-bill, sem estratégia | 2,5% | — |

Sem o juro do Tesouro, a estratégia praticamente não rende. Com ele, perde para o próprio T-bill.

## O veredito depende do *funding*?
**PARAR depende; "não passar" não depende.** O defeito registrado antes de rodar pesa: a curva de petróleo e gás pode ter sido cobrada duas vezes. Por isso, as versões de custo:

| Custo | Sharpe | Desde 2000 (SG Trend: 0,37) | Queda máxima | 2020–2023 (DBMF: +25,7%) |
|---|---|---|---|---|
| ***Funding* medido (vale para o veredito)** | 0,01 | −0,01 | −47% | −10,2% |
| Energia no piso de 1% † | 0,22 | 0,16 | −37% | −3,2% |
| Energia e TLT no piso † | 0,40 | 0,33 | −34% | +0,6% |
| Todos no piso de 1% (linha pré-registrada) | 0,53 | 0,47 | −33% | +6,3% |
| Nenhum custo † | 0,73 | 0,67 | −31% | +16,6% |
| Custos em dobro (pré-registrada) | −0,70 | — | −91% | — |

† Calculadas depois do resultado, para diagnóstico. "Nenhum custo" mantém 30% do capital sem juro.

- **Em nenhuma versão ela passa.** Mesmo sem custo algum, a queda máxima supera 25% e o DBMF vence de 2020 a 2023.
- **Corrigir só o defeito da energia não salva:** Sharpe de 0,22.
- **No lado mais otimista,** o resultado seria INCONCLUSIVO: há tendência (Sharpe 0,53, IC de 0,20 a 0,86), com queda grande demais.

## Por que falha
1. **O *funding* consome o ganho.** Sem custo, a regra rende ~8,4% a.a. acima do caixa; com o *funding* medido, 0,2%. O pior caso é o TLT: comprado paga 17% a.a. no xyz, e a posição em juros sozinha tira 63 pontos somados em 33 anos.
2. **Treze mercados não são treze apostas.** Cinco são metais. Em 2016 todos viraram juntos, e a carteira caiu 28% no ano **mesmo sem custos** (−35% com eles). Fundos de tendência usam dezenas de mercados, com muito peso em juros globais, que o xyz quase não tem.

**A taxa baixa não era o gargalo.** O gargalo é o *funding* e a falta de mercados.

## Limites
- O *funding* é de 180 dias de 2026 (97 no TLT), aplicado a 33 anos. É a melhor medida disponível, não a história real.
- 2024–2026 não foi testado, por falta de dados.
- Metais, Brent e juros longos sem conferência independente de preço.
- A escala por volatilidade usa 12 meses passados e reage tarde; a volatilidade obtida foi de 11,5%, contra 10% de alvo. Trocar isso agora seria ajustar a regra ao resultado.

## Dados
[`result.json`](2026-12-24-tendencia/result.json), [`costs.json`](2026-12-24-tendencia/costs.json) e [`manifest.json`](2026-12-24-tendencia/manifest.json) (SHA-256 dos 29 brutos, fora do git). Script: [`trend_diversified.py`](../../../tools/hyperliquid/trend_diversified.py).

## Consequência
Pelo plano, PARAR: não se propõe observação ao vivo. O fundador encerrou a frente em [D-031](../../DECISIONS.md).
