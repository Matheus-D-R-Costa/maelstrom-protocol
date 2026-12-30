# LP só com SOL na Meteora: confirmação em dezembro (D-043) — CONFIRMADO

**Data:** 2026-12-30. **Plano e regra:** [confirmação em dezembro](../../plans/2026-12-29-meteora-confirmacao-dezembro.md). **Script:** [`confirm.py`](../../../tools/meteora/confirm.py), sem mudança desde antes da coleta. **Resultado completo:** [`result.json`](2026-12-29-meteora-confirmacao/result.json).

**Veredito pela regra: CONFIRMADO.** De 01 a 21/12, depois da rede e da venda da memecoin a 1%, sobraram **+0,39% por SOL depositado**, com intervalo de 95% de +0,17% a +0,67%. Só nas 257 carteiras nunca lidas, +0,44% (+0,17% a +0,80%).

**CONFIRMADO não é PASSAR.** O ganho médio se repetiu em datas e carteiras novas, mas veio de poucas carteiras: **sem as 20 que mais contribuíram, sobra +0,04%, com intervalo que inclui zero**. Robô, conta, contrato e capital seguem não autorizados; a decisão volta ao fundador.

## A conta
| Parte | Dezembro | Outubro e novembro |
|---|---|---|
| Taxas recebidas | +1,31% | +1,29% |
| Variação de preço | −0,82% | −1,03% |
| **Resultado antes de custos** | **+0,50%** | **+0,26%** |
| Rede | −0,06% | −0,06% |
| Venda da memecoin a 1% | −0,05% | −0,05% |
| **Líquido** | **+0,39%** | **+0,15%** |

As taxas foram quase iguais. A diferença veio da perda menor com preço. Os intervalos dos dois períodos se sobrepõem, então não dá para dizer que dezembro foi melhor.

## Travas: passaram as três
1. **Amostra:** 323 carteiras, 451 moedas e 257 carteiras novas.
2. **Custo de rede:** medido por completo nos 432 sorteios elegíveis.
3. **Preço da memecoin:** 2,4% dos depósitos tinham preço acima do limite. Com o preço reduzido, o líquido cai para +0,32% (+0,11% a +0,60%) e o veredito não muda.

## Custo de venda e de rede
| Cenário | Líquido | Intervalo de 95% |
|---|---|---|
| **Regra: venda a 1%** | **+0,39%** | **+0,17% a +0,67%** |
| Venda dura: 5% se voltou mais de metade em memecoin | +0,33% | +0,11% a +0,61% |
| Venda dura e preço limitado juntos (conferência posterior) | +0,26% | +0,05% a +0,55% |

O intervalo do cenário duro não inclui zero, então o título não leva "sensível ao custo de venda".

- **Rede:** a média medida foi de **0,0005 SOL por posição** e a mediana, de 0,0001. A conta usa o piso de 0,005, cerca de nove vezes a média. Em posições de 20 SOL ou mais, a média foi de 0,0019.
- **Ponto em que o ganho zera:** venda a 9,4%, ou rede a 0,036 SOL por posição.
- **Rent não recuperado:** apareceu em 2 dos 432 sorteios, em três contas de 0,0264 SOL. Conferido à mão: o valor corresponde exatamente ao tamanho de uma conta de faixas de preço (*bin array*), na mesma tarifa por byte da conta de posição criada ao lado. A validação não tinha nenhum caso; agora a leitura também foi vista em dados reais.
- **Não medido:** transações que falharam, contas criadas em transação separada, fechamento separado do saque, taxas de robôs de terceiros e gorjetas a serviços que não a Jito. O custo real pode ser maior.

## Diagnósticos, já líquidos
| Recorte | Líquido | Intervalo de 95% | Memecoin que voltou | Carteiras | No azul? |
|---|---|---|---|---|---|
| Depósito ≥ 20 SOL | +0,51% | +0,07% a +1,10% | 3,8% | 98 | sim |
| Depósito de 1 a 5 SOL | +0,12% | +0,03% a +0,21% | 5,8% | 292 | sim |
| Profundidade > 40% | +0,37% | +0,13% a +0,71% | 4,2% | 302 | sim |
| Profundidade de 15% a 40% | +0,73% | +0,26% a +1,22% | 7,2% | 182 | sim |
| Taxa base ≥ 2% | +0,44% | +0,13% a +0,87% | 5,1% | 319 | sim |
| Taxa base ≥ 5% | +0,10% | −0,70% a +0,77% | 8,2% | 264 | **não** |
| Carteiras novas | +0,44% | +0,17% a +0,80% | 4,5% | 257 | sim |
| Carteiras já lidas | +0,21% | +0,01% a +0,48% | 5,0% | 66 | sim, no limite |

- **Não se repetiu:** taxa base ≥ 5% tinha ficado no azul na amostra antiga e agora não ficou.
- **Mudou a favor:** a faixa de 15% a 40%, da tese original, não tinha ficado no azul antes e agora ficou. São oito recortes; algum pode parecer bom por acaso.

## Onde o resultado é frágil
As contas abaixo, exceto a das 20 carteiras, foram feitas depois do resultado e não mudam o veredito.

| Sem… | Líquido |
|---|---|
| a melhor carteira | +0,27% (intervalo de +0,14% a +0,42%) |
| as 5 melhores | +0,17% |
| as 10 melhores | +0,10% |
| **as 20 melhores** | **+0,04% (−0,04% a +0,11%)** |
| o 1% de posições que mais ganhou | −0,10% |

- **20 das 323 carteiras trazem 92% do ganho.** Elas têm 21% dos depósitos. Na D-042, sem as 20 melhores dava −0,03%. Tirar só as melhores sempre puxa para baixo, mas nos dois períodos quase nada sobra.
- **Uma carteira traz 32% do ganho,** com 59 posições e duração mediana de 4 minutos. Quase tudo veio de uma única moeda.
- **A maioria das posições perde:** 38% terminam no azul. Entre as carteiras, são 61%.
- **As outras contas aguentam:** o intervalo fica acima de zero reamostrando por moeda ou por dia, e também em cada uma das três semanas.
- **Pista de repetição, não prova:** entre as carteiras já lidas, as 34 que ganhavam antes renderam +0,30% (+0,01% a +0,69%); as 32 que perdiam, +0,05% (−0,05% a +0,15%). São poucas, e a comparação não estava no plano.

## Coleta e conferência
- **Sem bloqueio:** 16.554 consultas à Solana e 17.485 à Meteora, todas aceitas, das 11h10 de 29/12 à 1h24 de 30/12. Nenhum teto foi atingido; tráfego de 11,9 GB.
- **Lacunas:** 25 dos 15 mil blocos vieram sem dado, e 9 das 1.827 criações não apareceram na API da Meteora. 70 posições seguiam abertas e contam pelo valor da leitura.
- **Repetições:** 20 endereços de posição foram criados mais de uma vez. Nenhum era elegível, então não afetam a conta.
- **Conta refeita com código separado:** mesmos números para o líquido, as carteiras novas, o custo de rede e a fração em memecoin. Os dados de entrada são os mesmos, então um erro da API da Meteora não apareceria.

## O que isso não responde
- **Se conseguiríamos fazer igual.** Mede a média de quem já faz. O resultado depende de estar entre poucas carteiras, e não sabemos se elas podem ser reconhecidas antes ou copiadas.
- **Se cabe num Vault.** Capital maior dilui as próprias taxas. O depósito mediano foi de 3,5 SOL.
- **Se vale em outro mercado.** São três semanas coladas no período anterior.
- **Risco em dólar.** O resultado é em SOL. Os percentuais são por depósito, não por mês nem sobre o capital da carteira.
