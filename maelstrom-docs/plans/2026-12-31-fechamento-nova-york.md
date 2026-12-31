# Fechamento de Nova York com ETFs 2× de uma ação só

**Status:** **proposta, à espera da revisão do fundador** (2026-12-31). Zero coleta. **Minha recomendação é não rodar;** o motivo está abaixo.

**Ideia, do [Motor 4](../raw/processed/2026-12-31-quinto-cerebro-motores-fora-da-caixa.md):** um ETF 2× precisa comprar mais quando a ação sobe e vender quando cai, perto do fechamento. Entrar às 15h30 na direção do dia e sair às 16h, pelos perps do xyz.

## Checagem rápida: passou
| Pergunta | Resposta |
|---|---|
| MU tem volume no xyz? | **Sim.** Mediana de US$ 121 milhões por dia útil em 20 dias até 22/12. NVDA, 270; TSLA, 33 |
| E perto do fechamento? | das 15h às 16h: MU US$ 7,6 milhões, NVDA 13,6, TSLA 1,4 |
| Há velas gratuitas de 5 minutos? | **Sim, só de 60 dias,** no Yahoo, por um endereço [não oficial](https://dev.to/avabuildsdata/how-to-get-historical-stock-data-from-yahoo-finance-without-paying-for-an-api-key-5ein) que pode mudar ou recusar |

Fonte do volume: arquivos da sondagem de 23/12, já em disco. Não calculei nenhum retorno.

## Por que eu não rodaria
1. **O teste de 60 dias não consegue decidir.** Com uns 80 casos e oscilação de 0,8% a 1,1% em meia hora, só enxerga um efeito de 25 a 34 bps. O esperado é 18 em MU, 6 em TSLA e 3 em NVDA. É o mesmo problema do Motor 1.
2. **O teto não chega à meta.** O próprio parecer estima de US$ 10 a 15 mil por mês com posição de US$ 1 milhão. Se nos limitarmos a 10% do que MU negocia na janela, a posição cai para perto de US$ 400 mil, e o ganho para uns **US$ 4 a 6 mil**.
3. **Só MU paga a conta.** O custo é de 2 a 4 bps; TSLA quase empata e NVDA não sobra.
4. **O MUU é instável.** Foi de [US$ 516 milhões para US$ 5,4 bilhões](https://finance.yahoo.com/markets/stocks/articles/muu-becomes-fourth-single-stock-215808242.html) entre janeiro e maio de 2026. Não achei o tamanho atual.

## O plano, se você quiser rodar mesmo assim
**Troca de dados:** velas de **1 hora**, que o Yahoo guarda por [até 730 dias](https://cran.r-project.org/web/packages/yfhist/refman/yfhist.html). O pregão começa às 9h30, então a última vela deve cobrir justamente das 15h30 às 16h. Confiro isso na primeira consulta; se não for assim, PARA.

| Item | Regra |
|---|---|
| Ações | MU só em 2026, quando o ETF ficou grande; TSLA e NVDA nos 730 dias |
| Caso | dia com movimento acima de 2% entre o fechamento anterior e as 15h30 |
| Medida | retorno das 15h30 às 16h, na direção do dia, menos 3 bps |
| Controle 1 | a mesma conta das 12h30 às 13h30. A janela de 12h às 12h30 só existe em velas de 5 minutos |
| Controle 2 | AMAT, LRCX e KLAC, no mesmo período. O maior ETF 2× de AMAT que achei tem [US$ 22 milhões](https://finance.yahoo.com/quote/AMAU/holders/); confiro LRCX e KLAC antes |
| Incerteza | sorteio de dias inteiros, porque as três ações andam juntas |

| Veredito | Condição |
|---|---|
| **SEGUE** | média líquida ≥ 8 bps com faixa de 95% acima de zero, MU positivo sozinho, e os dois controles abaixo de 3 bps |
| **PARAR** | média líquida < 4 bps, ou algum controle com metade do efeito ou mais |
| **INCONCLUSIVO** | o resto. **Sem segunda tentativa** |

**Mesmo com 730 dias, a chance de confirmar um efeito real de 9 bps é de só 40% a 60%.** Custo: até 10 consultas ao Yahoo, sem chave. HTTP 401, 403 ou 429: paro e aviso. Nada na Hyperliquid.

D-050, D-058, v5b, v6 e gravador intocados.
