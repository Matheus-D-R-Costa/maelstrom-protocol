# Custo de vender a memecoin na Meteora: offline (D-042, Parte 1)

**Data:** 2026-12-29. **Plano:** [Passo 2B](../../plans/2026-12-29-meteora-custo-de-venda.md). **Script:** [`exit_cost.py`](../../../tools/meteora/exit_cost.py), publicado antes de rodar. **Resultado completo:** [JSON](2026-12-29-meteora-custo-de-venda-offline.json). Zero consultas.

**Conclusão: a parada não foi acionada, e o offline não decide a questão.** Não há sinal de memecoin avaliada alto demais, mas a fração que volta em memecoin continua desconhecida. A Parte 2 segue não autorizada.

Todos os retornos abaixo já descontam 0,005 SOL por posição, **mas não a venda da memecoin**.

## Sinal de distorção: limpo
Posições com ganho de preço acima de 1% somam **0,02%** dos depósitos; a parada exigia mais de 5%. Isso não descarta preço baixo demais nem erros pequenos.

## Por tamanho de depósito
| Depósito (SOL) | Geral | Intervalo de 95% | G2 em novembro | Intervalo de 95% |
|---|---|---|---|---|
| 1–5 | +0,01% | −0,08% a +0,11% | −0,03% | −0,18% a +0,15% |
| 5–20 | +0,19% | +0,03% a +0,34% | +0,37% | +0,14% a +0,62% |
| 20–50 | +0,31% | +0,04% a +0,68% | +0,88% | +0,18% a +2,27% |
| 50–200 | +0,22% | +0,10% a +0,47% | +0,20% | amostra insuficiente (20 carteiras) |
| > 200 | +1,16% | amostra insuficiente (4 carteiras) | +0,27% | amostra insuficiente (2 carteiras) |
| **Todos** | **+0,20%** | **+0,11% a +0,32%** | — | — |

- **Depósitos de 1 a 5 SOL já empatam só com a rede.** São 62% das posições lidas e 21% dos depósitos ponderados. O custo fixo pesa mais neles, e os 0,005 SOL são hipótese.
- **O ganho está nos depósitos de 5 SOL ou mais.** O número de G2 em 20–50 SOL chama atenção, mas vem de 47 carteiras, tem intervalo largo e é um entre dez recortes.

## Top 20 de outubro, medidas em novembro
**Retorno do grupo: +0,24%, parecido com o geral.** Ter ficado entre as 20 maiores em outubro não trouxe retorno claramente melhor.

- **Persistência:** 14 ganharam, 4 perderam e 2 não tiveram posição elegível lida em novembro.
- **Concentração:** quatro carteiras somam cerca de 954 dos 1.134 SOL estimados no mês, 84% do total.
- **Perfil mediano das ativas:** depósito de 9,5 SOL, duração de 24 minutos, faixa com 52% de profundidade e cerca de 570 posições por mês.
- **Carteira mediana:** cerca de 12 SOL no mês.

A tese original usava faixa de 15% a 40%; as melhores carteiras usaram faixas mais largas. Os valores por mês são estimados a partir de até 40 pools por carteira.

## Perda de preço
| | Posições | Depósitos |
|---|---|---|
| Qualquer perda | 76% | 77% |
| Perda acima de 0,01% | 41% | 41% |

Boa parte das perdas é minúscula: o preço mal entrou na faixa.

## Fração em memecoin: o teto planejado não serve
Pela conta do plano, o teto de `f_meme` seria **39,6%**, sem contar as taxas pagas em memecoin. Nesse extremo, a venda a 1% levaria o retorno a −0,20%.

**Esse teto não é confiável, e a falha é do meu desenho.** Ele depende da margem que separa "sem perda" de "com perda". Eu fixei 0,01%; com 0,1% o teto seria 23%, e sem margem relevante, 73%. Os três passam dos 20% em que o ganho zera.

**Estimativa grosseira, feita depois e fora do plano:** se a liquidez estivesse espalhada por igual numa faixa de 50%, as perdas observadas sugeririam cerca de **8%** em memecoin, mais uma parte pequena das taxas. Com isso, a venda a 1% deixaria algo perto de +0,1%. É uma conta de ordem de grandeza e não substitui a medição.

## O que isso muda
- **A Parte 2 ainda faz sentido:** os valores plausíveis vão de uma sobra pequena até prejuízo, e só ela separa os dois.
- **A regra não muda.** O retorno zera se `f_meme` chegar a cerca de 20%.
- **Mesmo um SEGUE líquido seria fino** e usaria a mesma amostra.

**Conferência:** o retorno com custo de rede e o teto foram refeitos com código separado e bateram.
