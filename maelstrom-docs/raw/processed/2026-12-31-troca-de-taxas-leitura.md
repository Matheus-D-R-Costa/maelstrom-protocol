# Troca de taxas: leitura pública de Boros, Spectra, Exponent e RateX

**Data:** 2026-12-31. Só leitura de páginas públicas, a pedido do fundador. **Zero coleta, nenhum retorno medido.** Os números são de terceiros, de datas diferentes, e nem sempre concordam.

## Resposta: nenhuma tem tamanho para o nosso Vault
**Régua:** US$ 20 mil por mês com 20% de taxa pedem um motor que renda **US$ 100 mil por mês**.

| Protocolo | Dinheiro depositado | Taxas do protocolo inteiro | Leitura |
|---|---:|---:|---|
| **Boros** | US$ 4,8 a 7,5 milhões | US$ 41 mil em 30 dias | a única com volume; não fecha a conta |
| **Exponent** | US$ 60 milhões em novembro | US$ 25 mil em 30 dias (outra fonte: 246 mil) | pequena |
| **Spectra** | US$ 17 milhões em novembro | US$ 7,7 mil no 3º trimestre | muito pequena |
| **RateX** | US$ 1,5 a 4,2 milhões | US$ 11 mil em 30 dias | encolheu mais de 95% desde 2025 |

Fontes: DefiLlama para [Boros](https://defillama.com/protocol/boros), [Exponent](https://defillama.com/protocol/exponent), [Spectra](https://defillama.com/protocol/spectra) e [RateX](https://defillama.com/protocol/ratex), lidas por resumo de busca; [outra leitura da Exponent](https://defionsolana.com/apps/exponent/); [Boros na Crypto Briefing](https://cryptobriefing.com/pendle-boros-25-billion-trading-volume/), também por resumo, porque a página recusou o acesso e não contornei.

## Boros: o volume engana
O mercado troca a taxa de *funding* variável por uma fixa. O volume impressiona: US$ 1,45 bilhão em 30 dias. Mas é valor de referência, não dinheiro em jogo.

- **Viver das taxas:** todas somadas, de todos os participantes, são US$ 41 mil por mês. Menos da metade do que precisamos.
- **Viver do prêmio:** com 10% dos US$ 84 milhões em aberto, a taxa fixa teria de superar a realizada em **14% ao ano**. A 3% ao ano, renderia US$ 21 mil por mês, ou US$ 4 mil para nós.
- **E se voltar ao pico?** Os contratos em aberto bateram [US$ 438 milhões em 26/11](https://beincrypto.com/pendle-shares-q4-2026-update/). Com 10% disso, bastaria um prêmio de 2,7% ao ano. **É o único cenário em que a conta fecha,** e não achei nenhum estudo que mostre que o prêmio existe.
- **O cofre de liquidez não é neutro:** funciona como uma [posição comprada na taxa](https://docs.pendle.finance/boros-docs/interest-rate-trading/vaults), e os [depósitos têm teto](https://docs.pendle.finance/boros-dev/Mechanics/AMM) definido pela administração.
- **Já sabíamos parte disso:** a [D-032](../../DECISIONS.md) deixou a Boros na reserva por ser pequena e sem lado fixo no prêmio.

## As outras três
- **Exponent:** tem [cofres com gestor e taxa própria](https://v2-docs.exponent.finance/user-documentation/strategy-vaults), o formato certo. Mas, rendendo 8% ao ano, precisaríamos de US$ 15 milhões, ou um quarto de tudo o que há lá. Não confirmei se criar cofre é livre.
- **Spectra:** o maior cofre com curador que achei tem cerca de [US$ 3 milhões](https://www.spectra.finance/markets).
- **RateX:** o volume total é de cerca de US$ 1 milhão em 30 dias.

## Decisão: descartadas
**O fundador aprovou em 31/12** ([D-061](../../DECISIONS.md)). A recomendação foi:

**Descartar as quatro,** como as pontes. O motivo é tamanho, não prova de que perdem dinheiro. Se a Boros voltar a passar de US$ 400 milhões em aberto por três meses, vale reler.

D-050, D-058, v5b, v6 e gravador intocados.
