# Porta de entrada PT/YT da Pendle (D-032)

**Status:** **executada em 2026-12-24: INCONCLUSIVO**, ver [relatório](../raw/processed/2026-12-24-pendle-porta-report.md). Regra registrada antes da contagem. Um dia, dados públicos gratuitos, só desta máquina. v5b e v6 intocadas.

**Pergunta:** existem dados e liquidez para testar, depois, se quem compra PT recebe um prêmio de quem compra YT? **Esta porta não calcula taxa, prêmio nem retorno.**

**Já visto antes da regra:** a API lista 870 mercados (84 ativos e 786 inativos), e um mercado de teste trouxe os campos completos. O TVL total da Pendle, de cerca de US$ 570 mi, saiu na imprensa. O [estudo com 340 mercados](https://arxiv.org/html/2610.34930) e os episódios de quebra são conhecidos. As fontes de empréstimo respondem e começam em 2023 e 2024.

## Critérios

| Critério | PASSAR exige |
|---|---|
| **1. Amostra** | ≥ 100 mercados vencidos **limpos**, ≥ 25 protocolos e ≥ 24 meses de vencimento distintos |
| **2. Quebrados** | ≥ 3 das 6 famílias com histórico diário na data da quebra e 7 dias depois; nenhuma família que exista na Ethereum pode faltar por completo no catálogo |
| **3. Histórico** | ≥ 90% dos limpos com ≥ 90% dos dias completos e taxa realizada que não esteja congelada em metade ou mais dos dias |
| **4. Liquidez** | capacidade ≥ US$ 5 mi hoje, com ≥ 10 protocolos que comportem US$ 50 mil cada |

- **Limpo:** vida ≥ 30 dias, liquidez mediana do pool ≥ US$ 1 mi e sem programa de pontos, porque os pontos são parte do que o comprador de YT paga e não têm preço histórico.
- **Famílias quebradas:** USD0++ (10/01/2025), ezETH (24/04/2024), xUSD (04/11/2025), deUSD (06/11/2025), USDX (06/11/2025) e USR/RLP (22/03/2026).
- **Capacidade por mercado:** o menor entre 5% do pool e 10% do volume de 30 dias (30 × a mediana diária). Só entram mercados com ≥ 30 dias até vencer. O piso de US$ 5 mi renderia US$ 100 mil por ano com um prêmio **suposto** de 2%.

## Veredito
- **PASSAR:** os quatro. Só permite **propor** o teste de retorno, com novo plano e novo aval.
- **PARAR:** menos de 50 mercados limpos, menos de 70% com bom histórico ou capacidade abaixo de US$ 1 mi.
- **INCONCLUSIVO:** o resto.

## Conferência contra a lista filtrada
A API avisa que só traz mercados "whitelisted", o que poderia esconder os que quebraram. A lista é comparada com todos os mercados criados pelas fábricas da Pendle na Ethereum. Nas outras redes essa conferência não é feita.

## De carona, sem veredito
Só a **existência** de histórico diário das taxas de empréstimo na Aave e na Morpho e os dias em comum com os PT de USDe. Nenhuma diferença de taxa é calculada.

## Limites
- Limite da Pendle: 200 unidades por minuto; o script usa no máximo 170. Um HTTP 429 interrompe a coleta.
- Não mede o deslizamento de uma ordem real, nem confere na blockchain a taxa realizada publicada pela API.

Script: [`pt_gate.py`](../../tools/pendle/pt_gate.py).
