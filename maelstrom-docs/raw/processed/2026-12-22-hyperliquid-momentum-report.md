# Tendência e momentum nos 10 perps: teste kill-fast offline (Hyperliquid)

**Veredito pré-registrado: PASSAR, pela M2 (força relativa).** No custo base, a M2 teve CAGR líquido de +62,9% a.a., Sharpe 1,53, as duas metades positivas (+9,9% e +141,5% a.a.) e nenhuma moeda acima de 28% do ganho. A M1 (tendência por moeda) teve CAGR de +77,6% e Sharpe 1,74, mas **falhou** porque a primeira metade foi negativa (−14,0% a.a.).

Pelo plano, PASSAR só justifica **testar fora da amostra, numa janela maior ou em shadow**. Não é estratégia aprovada nem autoriza capital, e a amostra é curta (ver Limites).

- **Execução:** 2026-12-22, 100% offline, **zero consultas à API**, OCI intocada.
- **Regras:** pré-registradas no [plano](../../plans/2026-12-22-hyperliquid-momentum.md) (`e888f6e`).
- **Script:** `tools/hyperliquid/momentum.py`, com 7 testes, commitado antes da rodada (`e1e729b`). Os diagnósticos foram acrescentados depois e não mudam o critério.
- **Dados:** os `data-*.json` da [etapa A do Bloco 2](2026-12-22-hyperliquid-bloco2-stage-a/). Resultado completo em [analysis.json](2026-12-22-hyperliquid-momentum/analysis.json).

## Janela
- **Período:** dias UTC completos de 2026-05-29 a 2026-12-21.
- **Avaliação:** 192 dias, depois de 14 dias de aquecimento. Metades de 96 dias cada.

## Resultado (líquido de custos e *funding* real)

| Estratégia | Custo | CAGR a.a. | Retorno no período | Sharpe | Maior queda | Metades (CAGR a.a.) | Maior moeda | Giro (× patrimônio) |
|---|---|---|---|---|---|---|---|---|
| **M1 tendência** | base | **+77,6%** | +35,3% | 1,74 | −18,0% | **−14,0%** / +266,8% | 24% | 43,6 |
| M1 tendência | pess. | +32,0% | +15,7% | 0,93 | −24,2% | −40,8% / +194,1% | 35% | 43,6 |
| **M2 força relativa** | base | **+62,9%** | +29,3% | **1,53** | −24,9% | **+9,9% / +141,5%** | 28% | 40,7 |
| M2 força relativa | pess. | +23,5% | +11,7% | 0,77 | −26,1% | −19,3% / +89,1% | 46% | 40,7 |
| Comprar e segurar BTC | base | −54,7% | −34,1% | −1,33 | −52,7% | +83,8% / −88,9% | — | 1,0 |
| Cesta igual das 10 | base | +37,5% | +18,2% | 0,80 | −41,4% | +238,8% / −44,2% | 102% | 1,0 |

- O CAGR anualiza 192 dias e por isso infla a leitura. O "retorno no período" mostra o ganho de fato: +29,3% na M2 e +35,3% na M1.
- **Contribuição por moeda, M2 base** (pontos de retorno somados): ONDO +8,2, NEAR +8,1, INIT +6,8, HYPE +5,3, ZEC +3,2, ETH +1,3, BTC +1,3, SOL +0,1, XRP −1,9, WLD −3,3.
- **Contribuição por moeda, M1 base:** SOL +8,0, ONDO +7,3, INIT +6,0, NEAR +5,7, ETH +4,6, BTC +4,2, ZEC +2,6, WLD +2,5, XRP +1,0, HYPE −8,2.

## Diagnósticos (só descritivos, não mudam o veredito)
- **Ponta comprada × vendida, custo base, contribuição bruta antes de custos:**
  - M1: comprada +22,2, vendida +20,3. As duas pontas ganharam.
  - M2: comprada +40,4, vendida −3,2. O ganho da M2 veio de comprar as mais fortes; vender as mais fracas quase não rendeu num mercado de queda.
- **Execução com 1 dia de atraso:**
  - M1: CAGR +120,6%, Sharpe 2,28, metades −6,7% / +421,7%;
  - M2: CAGR +101,4%, Sharpe 2,13, metades +40,1% / +189,6%.
  - O resultado não piora com o atraso. Isso pesa contra informação do futuro vazando no teste, mas também mostra que o número depende muito de qual dia exato entra ou sai, o que é próprio de uma amostra curta.

## Leitura
- **Tendência funcionou neste período e reversão não.** É coerente com o Bloco 2: vender depois de alta brusca perdeu (−159 bps em 24 h), porque a alta continuou.
- **O resultado é fortemente concentrado no tempo.** A segunda metade (set–dez/2026, BTC caindo) explica a maior parte nas duas variantes. Na M2, a primeira metade foi só levemente positiva: +9,9% a.a., cerca de +2,5% em 96 dias.
- **O cenário pessimista derruba a M2** para Sharpe 0,77 e primeira metade negativa. O resultado depende de custo perto do base.
- **Nenhuma moeda domina.** A maior fatia é 28% na M2 e 24% na M1.

## Limites
- **Uma janela, um regime:** 192 dias, majoritariamente de queda. Tendência costuma ir bem em mercado direcional e mal em mercado lateral; esta janela não mostra o lateral.
- **Viés de sobrevivência:** as 10 moedas são as mais negociadas **hoje**. Escolher moedas que sobreviveram e ganharam volume favorece quem comprou as fortes, exatamente o lado que gerou o ganho da M2.
- **Execução:** fechamento diário, sem *stops* nem caminho dentro do dia, e sem limite de alavancagem por conta.
- **Poder estatístico baixo:** um Sharpe de 1,5 em ~6 meses tem intervalo de confiança muito largo.

## Próximo passo sugerido (exige autorização)
Teste fora da amostra numa janela maior:
- **Dados:** velas diárias e *funding* desde 2023, num universo congelado por regra de volume **na data** (não as 10 de hoje), com as mesmas regras e critérios.
- **Custo estimado:** ~1 consulta de velas diárias por moeda mais ~35 páginas de *funding* por moeda e por ano de histórico, desta máquina local. Algumas centenas de consultas, a dimensionar no plano.
