# Porta de entrada PT/YT da Pendle (D-032): INCONCLUSIVO

**Data:** 2026-12-24. [Regra](../../plans/2026-12-24-pendle-pt-porta.md) registrada antes da contagem. Nenhuma taxa, prêmio ou retorno foi calculado.

| Critério | Exigido | Medido | |
|---|---|---|---|
| **1. Amostra** | 100 mercados limpos, 25 protocolos, 24 meses | 126, 54 e 31 | passa |
| **2. Quebrados** | 3 famílias cobertas, nenhuma escondida | 2 cobertas, deUSD escondida | **falha** |
| **3. Histórico** | 90% dos limpos | 87,3% | **falha por pouco** |
| **4. Liquidez** | US$ 5 mi, 10 protocolos com US$ 50 mil | US$ 1,08 mi e 5 | **falha** |

O limite de PARAR na liquidez era US$ 1 mi. A capacidade ficou 8% acima dele.

## A lista da Pendle esconde os que quebraram
- As cinco fábricas da Ethereum criaram 703 mercados; **177 não aparecem na API**. Entre eles há testes e duplicatas.
- Também faltam mercados que estavam **abertos na data da quebra**: xUSD, sdeUSD, RLP e wstUSR.
- Consultados pelo endereço, os de xUSD (pool de até US$ 7,5 mi), RLP (US$ 8,9 mi) e wstUSR (US$ 0,3 mi) ainda têm histórico. Os dois de sdeUSD respondem 404 ([detalhes](2026-12-24-pendle-porta/hidden-markets.json)).
- Nenhum dos 126 mercados limpos teve queda diária de 5% ou mais entre os estáveis. **Um teste de retorno feito só com a lista pública pareceria mais seguro do que a realidade.**
- Nas outras redes essa conferência não foi feita.

## Liquidez
São 69 mercados com 30 dias ou mais até vencer, US$ 71 mi nos pools e cerca de US$ 1,7 mi de volume diário mediano somado. Pela regra (5% do pool e 10% do volume de 30 dias), cabe US$ 1,08 mi. Com o prêmio **suposto** de 2%, seriam uns US$ 21 mil por ano.

## Histórico
Dos 126 limpos, 16 têm a taxa realizada parada em metade ou mais dos dias. Em parte deles isso pode ser legítimo, como em ativos cuja taxa muda pouco. O critério não foi afrouxado.

Outros 391 mercados grandes ficaram fora por terem programa de pontos.

## De carona: taxas de empréstimo
Existe histórico diário gratuito, sem veredito e sem cálculo de diferença:

| Série | Início | Dias em comum com PT de USDe |
|---|---|---|
| Aave USDC e USDT | fev/2023 | 1.031 |
| Aave PYUSD | fev/2024 | 1.031 |
| Rendimento do sUSDe | fev/2024 | 1.031 |
| Morpho sUSDe/USDC | nov/2024 | 766 |
| Morpho sUSDe/PYUSD | dez/2025 | 375 |

## Mudanças durante a execução
- O Blockscout bloqueou o acesso automático. A lista de mercados criados veio de um nó público da Ethereum, que respondeu um 429 a 8 consultas simultâneas; o ritmo foi reduzido. Os critérios não mudaram.
- A consulta pelo endereço dos mercados ausentes foi feita depois do veredito e não o altera.

## Limites
Capacidade é uma regra de bolso, não uma cotação real. Ordens limitadas fora do pool não foram contadas. Script: [`pt_gate.py`](../../../tools/pendle/pt_gate.py); números em [`result.json`](2026-12-24-pendle-porta/result.json).
