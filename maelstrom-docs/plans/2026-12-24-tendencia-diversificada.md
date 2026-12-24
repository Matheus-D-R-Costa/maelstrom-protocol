# Plano pré-registrado: tendência diversificada fora de cripto (D-030)

**Status:** **executado em 2026-12-24: PARAR**, ver [relatório](../raw/processed/2026-12-24-tendencia-report.md). Aprovado pelo fundador em 2026-12-24, sem mudança de critério. Os detalhes da seção 7, o script e os custos foram commitados antes de rodar. Origem: [pesquisa de literatura](../wiki/literatura-vetores-2026-12.md). v5b e v6 intocadas.

**Pergunta:** a regra clássica de tendência, só nos mercados negociáveis no xyz e com os custos de lá, rende mais por unidade de risco que um produto de tendência pronto e que o caixa em dólar?

## 1. Fonte: existe, com um buraco

| Dado | Fonte gratuita | Cobertura |
|---|---|---|
| Futuros por contrato, com rolagem explícita | [pysystemtrade](https://github.com/pst-group/pysystemtrade/tree/develop/data/futures) | 1970–1999 até **28/03/2024** |
| Índice SG Trend (fundos reais, já sem as taxas) | [Curvo](https://curvo.eu/backtest/en/market-index/sg-trend?currency=usd), mensal | 2000 a 2026 |
| Fator de tendência acadêmico | [AQR](https://www.aqr.com/Insights/Datasets), mensal | 1985 a mai/2026 |
| Juro do caixa (T-bill de 3 meses) | FRED `DTB3` | 1954 a hoje |

**Conferência feita:** nas variações mensais, a correlação com fontes oficiais é de 0,99 em S&P, Nasdaq, euro e iene (FRED), e 0,93 em petróleo WTI e gás (EIA, que usa outro contrato). Metais, Brent e juros longos não têm conferência independente. Faltam preços de rolagem em 22 datas da prata e em até 2 dos demais mercados; nesses dias o retorno conta como zero.

**Buraco:** de abr/2024 a dez/2026 não achei futuros gratuitos com rolagem. O Yahoo recusou as consultas, o Stooq exige navegador e a EIA parou em 2024. **O teste não verá 2024–2026.** Fundos tiveram anos fraco (2025) e bom (2026) nesse trecho, então ele não é neutro.

**ETF:** só tenho retornos anuais do DBMF, de agregadores. A série mensal oficial não foi obtida.

## 2. Mercados (13)
Critério: ≥ US$ 1 milhão por dia no xyz na sonda de 23/12 **e** ≥ 20 anos de futuros.
- **Índices:** S&P 500, Nasdaq 100
- **Energia:** WTI, Brent, gás natural
- **Metais:** ouro, prata, cobre, platina, paládio
- **Moedas:** euro, iene
- **Juros:** título longo dos EUA (no xyz, TLT)

Ações individuais e índices de um só país (Coreia, Japão) ficam fora por falta de histórico. **Viés conhecido:** a lista é a de hoje.

## 3. Regra única
- **Sinal:** retorno dos últimos 12 meses do futuro, com rolagem. Positivo compra, negativo vende.
- **Peso:** risco igual por mercado (inverso da volatilidade de 60 dias).
- **Carteira:** escalada para 10% de volatilidade ao ano, pela volatilidade dos 12 meses anteriores; exposição bruta máxima de 3×.
- **Troca:** mensal. Sinal no fechamento do último dia útil, execução no fechamento seguinte.
- **Período:** jan/1991 a mar/2024. Cada mercado entra quando completa 12 meses de dados.
- **Sem variantes.** Outras janelas ou pesos não serão rodados.

## 4. Custos
- **Taxa:** 0,9 bp por lado; ouro, 9 bps.
- **Spread e impacto:** 2 bps por lado; 5 bps em cobre, platina, paládio, euro, iene e TLT, que têm volume baixo.
- ***Funding*:** o futuro já embute o juro do financiamento. O custo extra do xyz é a diferença entre o *funding* real e o T-bill: positiva pesa em quem compra, negativa em quem vende. Só a parte que prejudica entra; a favorável é ignorada. Piso de 1% a.a. sobre cada posição.
  - Em 30 dias de dados em disco: S&P 2,1% a.a., Nasdaq 1,7%, WTI −8,0%, ouro 6,6%. Faltam os outros nove.
  - **Etapa 0:** coletar 180 dias dos 13 mercados, com ≤ 130 consultas gratuitas desta máquina, após conferir que o IP difere do da OCI. Os valores são fixados e commitados **antes** do teste.
- **Caixa:** 70% do capital rende T-bill; 30% fica como margem na Hyperliquid, sem render.
- **Estresse (só informativo):** todos os custos em dobro.

## 5. Critérios

| # | Critério | Exigido |
|---|---|---|
| 1 | Sharpe líquido acima do caixa, 1991–2024 | ≥ 0,40, com IC 95% acima de zero |
| 2 | Estabilidade | retorno acima do caixa positivo em 1991–2007, em 2008–2024 e nos últimos 10 anos |
| 3 | Contra produto pronto | Sharpe maior que o do SG Trend, de 2000 a mar/2024 |
| 4 | Risco | queda máxima ≤ 25% e nenhum mercado com mais de 35% do lucro |

- **PASSAR:** os quatro. Só permite *propor* uma observação ao vivo sem dinheiro.
- **INCONCLUSIVO:** 1 e 2 passam, mas 3 ou 4 falha.
- **PARAR:** 1 ou 2 falha.

**Por que o SG Trend decide, e não o ETF:** são 24 anos contra 4 anos cheios do DBMF (2020–2023). O DBMF aparece ao lado, ano a ano. Se ele ganhar da regra nesses 4 anos, um PASSAR vira INCONCLUSIVO.

**Conferência do código:** a correlação mensal com o fator da AQR precisa ser ≥ 0,5. Abaixo disso, procuro erro antes de ler o resultado.

IC por *bootstrap* em blocos de 12 meses, 10 mil sorteios. Script e testes são commitados antes de rodar. Brutos fora do git, com `manifest.json`.

## 6. O que esperar
- **Precisão:** com 33 anos, um Sharpe de 0,40 dá t ≈ 2,3. O teste distingue "existe" de "não existe", mas não 0,3 de 0,5.
- **Tamanho:** passar no limite (Sharpe 0,40 a 10% de volatilidade) significa ~4% a.a. acima do caixa. **Isso não leva à meta de US$ 20 mil por mês com capital pequeno.** Seria uma base estável.
- **Ouro caro:** a taxa de 9 bps o torna o mais caro dos 13.
- **Risco não medido:** falha da Hyperliquid, do criador xyz ou do oráculo, e preço com a bolsa fechada.

## 7. Detalhes fixados antes de rodar
O plano aprovado não dizia; nenhum muda critério.
- **Iene:** o xyz cota dólar/iene, ao contrário do futuro. O sinal do *funding* é invertido.
- ***Funding* e T-bill:** médias dos mesmos 180 dias, ou desde a listagem se for mais curta. Valores em [`costs.json`](../raw/processed/2026-12-24-tendencia/costs.json), aplicados a toda a história.
- **Sharpe:** retornos mensais acima do T-bill, vezes √12. A queda máxima usa o retorno total diário.
- **Últimos 10 anos:** abr/2014 a mar/2024. **SG Trend:** de fev/2000, primeiro mês com retorno.
- **Fatia por mercado:** ganho líquido somado do mercado ÷ ganho líquido somado da carteira, sem juro do caixa.
- **DBMF:** vence se o retorno total composto de 2020 a 2023 for maior.
- **Linha descritiva pedida pelo fundador:** o mesmo resultado com 0% de juro no caixa. Não entra em critério.
- **Defeito conhecido, visto nos custos e registrado antes de rodar:** em petróleo e gás, o *funding* do xyz (Brent −27% a.a., WTI −15%, gás +28%) reflete em boa parte a curva dos futuros, que o retorno com rolagem já embute. A regra aprovada pode contar esse custo duas vezes, e aplica 180 dias de 2026 a 33 anos. **O critério não muda.** Uma linha informativa mostra o resultado só com o piso de 1% para todos, o lado otimista.

Script: [`trend_diversified.py`](../../tools/hyperliquid/trend_diversified.py).
