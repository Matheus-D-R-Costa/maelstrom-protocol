---
titulo: "O Que a Literatura Diz Sobre os Vetores do Maelstrom (dez/2026)"
tipo: wiki
status: draft
atualizado: 2026-12-24
decisoes: []
supersede: []
---

# O Que a Literatura Diz Sobre os Vetores do Maelstrom (dez/2026)

A literatura recente reforça que copiar carteiras não paga depois de atraso e custo; o único vetor novo com base histórica longa, seguir tendência fora de cripto, foi testado no mesmo dia e deu PARAR.

**Hub:** liga cópia de traders, HIP-3, mercados de previsão e motor multi-bloco. **Pesquisa na internet pedida pelo fundador em 2026-12-24. Não é teste, decisão nem autorização de frente nova; a pausa até 19–21/01 ([D-029](../DECISIONS.md)) continua.** Vários textos são *preprints*, sem revisão por pares.

## 1. Copiar carteiras: habilidade existe, mas dura segundos
- **Hyperliquid, por carteira** ([Zhai, 2026](https://arxiv.org/abs/2608.04373); 147 mil carteiras, jul/2026):
  - quem acerta o preço logo após a ordem continua acertando nos dez dias seguintes (correlação de 0,52);
  - o ganho fica nos 10% melhores e vale 2,1 bps em 10 segundos, contra taxa taker de 4,5 bps por lado;
  - o próprio autor diz que, como estratégia taker isolada, o sinal não cobre a taxa; ele serve a quem já é *market maker*.
- **Polymarket** ([Jia e Sun, 2026](https://arxiv.org/abs/2610.34754)): a cópia ao vivo perdeu. No papel ganhou, mas sem o maior evento o resultado vira prejuízo. Amostra minúscula (20 compras reais).
- **Polymarket** ([Oliphant, 2026](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6670318), só o resumo): copiar rendeu 1,62 p.p. acima das outras apostas do mesmo seguidor. Isso não mostra lucro. [Outro artigo](https://www.sciencedirect.com/science/article/pii/S1544612326017496) conclui, já no título, que preços de entrada realistas transformam o lucro aparente em prejuízo (texto não acessado).

**Consequência para o [teto estrutural](teto-estrutural-copy-perps-hyperliquid.md):** a Ideia 1 (*markout* de +4 h a +72 h) não tem apoio aqui. A persistência foi medida em 10 segundos e o efeito acompanhado só até 5 minutos; a v5b detecta em ~29–42 s. Medir isso nos logs em 21/01 continua grátis, mas a expectativa deve ser baixa.

## 2. Outros vetores

| Vetor | O que a evidência mostra | Leitura |
|---|---|---|
| Vender volatilidade de BTC/ETH | [Estudo independente](https://bryanvine.github.io/alpha-research/paper1.html): Sharpe do BTC cai de 2,82 (2021–23) para 0,27 (2024–26); ETH fica negativo | Prêmio quase esgotado |
| Azarões na Polymarket | [586 milhões de compras](https://arxiv.org/html/2609.12878v1): azarões perdem 6,3%, favoritos ganham 0,28%, sem taxas e sem anualizar | Combina com [D-026](../DECISIONS.md): não paga |
| Horário (a cada 15 min) | [Binance, 6 moedas](https://arxiv.org/html/2607.09426v2): ~0,5 bp por evento, contra 10 bps de ida e volta | Não paga |
| Tendência só em BTC | Os resultados divergem; a queda máxima costuma diminuir, o ganho extra não é firme | Controle de risco, não motor |
| HLP | [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis): ~41% de todo o lucro veio de dois eventos, em menos de duas semanas | A média anual engana; retorno em saltos |
| *Funding* fixo (Boros) | Nenhum estudo sério de retorno encontrado | Sem evidência |

## 3. O candidato novo: tendência diversificada fora de cripto
**Ideia:** comprar o que sobe e vender o que cai, em ritmo lento, em índices, petróleo, metais, gás, moedas e juros, usando os perps do xyz.

**Por que é diferente do que já falhou:** [D-017 e D-018](../DECISIONS.md) testaram momentum em altcoins, que sobem e caem juntas. Aqui os mercados têm causas diferentes, e o histórico é longo:
- [67 mercados desde 1880](https://fairmodel.econ.yale.edu/ec439/hurst.pdf): Sharpe ~0,77 simulado;
- na prática, bem menos: o índice SG Trend, de fundos reais e líquido de taxas, teve [5,6% a.a., Sharpe 0,36 e queda máxima de 20,7%](https://curvo.eu/backtest/en/market-index/sg-trend?currency=usd) de 2000 a ago/2026, com seis anos para se recuperar;
- em 2026, [+14,4% até outubro](https://www.toptradersunplugged.com/trend-following-performance-report-october-2026/). É um ano bom, não a média.

**O que o torna viável agora:** 134 dos 140 mercados do xyz estão em *growth mode*. Pela [fórmula oficial](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees), o taker paga **0,009% por lado**, contra 0,045% nos perps nativos. O ouro é exceção (0,09%).

**O que pode matá-lo:**
1. **Poucos mercados.** São uns 12 com volume utilizável, e juros quase não há (só TLT, US$ 1,4 mi por dia). Em commodities, usar só os 10 mais líquidos corta o Sharpe teórico [quase pela metade](https://quantica-capital.com/en/publication/qi-2025Q1).
2. ***Funding*.** Comprado em prata pagou [1,9% em 90 dias](https://hyperliquidguide.com/ecosystem/what-hyperliquid-perps-cost), ~8% a.a. sobre a posição; em petróleo, recebeu.
3. **Retorno pequeno.** A 5% a.a., a meta de US$ 20 mil por mês exigiria ~US$ 4,8 milhões. E parte dos 5,6% do índice é juro do caixa.
4. **Sem vantagem própria.** É um prêmio conhecido, vendido em fundos e ETFs. O motor teria de ganhar deles, não de zero.
5. **Prova lenta.** Com Sharpe 0,4, são ~25 anos de dados para t = 2. Um teste ao vivo de 30 dias não diria nada; o teste teria de ser histórico, com futuros.

## 4. O teste
O fundador autorizou checar a fonte e escrever o plano ([D-030](../DECISIONS.md)); depois aprovou rodar. **Resultado: PARAR** ([relatório](../raw/processed/2026-12-24-tendencia-report.md)): o *funding* do xyz consome o ganho, e os metais viram juntos. O desenho foi o do [plano pré-registrado](../plans/2026-12-24-tendencia-diversificada.md):
- uma única regra clássica (tendência de 12 meses, risco igual por mercado, troca mensal), sem busca de parâmetros;
- só mercados que existem no xyz, com 20+ anos de futuros; a fonte gratuita existe, mas para em março de 2024;
- custo e *funding* reais do xyz;
- a barra é render mais, por unidade de risco, que um ETF de tendência e que o caixa em dólar.

## Fonte
Pesquisa na internet em 2026-12-24, pelas ligações acima. Zhai e Jia/Sun foram lidos em trechos do PDF; as demais páginas, por resumo automático. Contagem e volumes do xyz: bruto da [sonda HIP-3](hip3-mercados-hyperliquid.md) de 2026-12-23.

## Páginas relacionadas
- [Teto Estrutural do Copy Trading de Perps](teto-estrutural-copy-perps-hyperliquid.md)
- [Mercados HIP-3 na Hyperliquid](hip3-mercados-hyperliquid.md)
- [O Que É Previsível na Cópia de Traders](o-que-e-previsivel-hyperliquid.md)
- [Motor Consolidado Multi-Bloco](motor-consolidado-multibloco-hyperliquid.md)
- [Execução com Identidade de Carteira e Alpha Skew — Hyperliquid](execucao-identidade-carteira-skew-hyperliquid.md)
