# LP só com SOL na Meteora: resultado depois de vender a memecoin (D-042, Passo 2B) — SEGUE líquido

**Data:** 2026-12-29. **Plano e regra:** [Passo 2B](../../plans/2026-12-29-meteora-custo-de-venda.md). **Script:** [`exit_cost.py`](../../../tools/meteora/exit_cost.py), sem mudança desde a publicação. **Resultado completo:** [`result.json`](2026-12-29-meteora-custo-de-venda/result.json).

**Veredito pela regra: SEGUE líquido.** Com 0,005 SOL de rede por posição e venda da memecoin a 1%, sobram **+0,15% por SOL depositado**, com intervalo de 95% de +0,06% a +0,26%.

**SEGUE líquido não é PASSAR.** Usa a mesma amostra do Passo 2, os custos são hipóteses, e o ganho depende de poucas carteiras. O Passo 3 não está autorizado; a decisão volta ao fundador.

## A conta
| Parte | % do depósito |
|---|---|
| Resultado antes de custos | +0,26% |
| Rede (0,005 SOL por posição) | −0,06% |
| Venda da memecoin a 1% | −0,05% |
| **Líquido** | **+0,15%** |

**Voltou em memecoin só 5,4% do depósito** (`f_meme`), bem abaixo dos cerca de 20% que zerariam o ganho. A estimativa grosseira do offline era de 8%.

| Custo de venda | Líquido | Intervalo de 95% |
|---|---|---|
| 0,5% (informativo) | +0,17% | +0,08% a +0,29% |
| **1% (regra)** | **+0,15%** | **+0,06% a +0,26%** |
| 2% (informativo) | +0,09% | +0,005% a +0,20% |

## Travas de dados: passaram as três
1. **Amostra:** 364 carteiras e 1.200 moedas.
2. **Mesmos dados:** as 78.229 posições foram achadas, todas dentro da tolerância de 1%.
3. **Preço da memecoin:** 742 posições, com 0,7% dos depósitos, tinham preço acima do limite. Com o preço reduzido, o líquido cai para +0,13% (+0,04% a +0,23%) e o veredito não muda.

**Coleta:** 15.831 consultas à Meteora, todas com sucesso, das 09h16 às 10h46.

## Diagnósticos, já líquidos
| Recorte | Líquido | Intervalo de 95% | `f_meme` | Carteiras | No azul? |
|---|---|---|---|---|---|
| G1, novembro | +0,23% | +0,05% a +0,51% | 5,2% | 249 | sim |
| G2, novembro | +0,32% | +0,12% a +0,67% | 5,2% | 186 | sim |
| G3, novembro | +0,02% | −0,38% a +0,49% | 7,6% | 40 | não |
| Faixa de 15% a 40% | +0,19% | −0,12% a +0,60% | 9,6% | 250 | não |
| 1–5 SOL | −0,05% | −0,15% a +0,04% | 6,7% | 343 | não |
| 5–20 SOL | +0,13% | −0,03% a +0,28% | 5,6% | 244 | não |
| 20–50 SOL | +0,27% | +0,0003% a +0,63% | 4,4% | 92 | sim, no limite |
| 50–200 SOL | +0,18% | +0,07% a +0,41% | 4,2% | 43 | sim |
| > 200 SOL | +0,97% | — | 19,0% | 4 | amostra insuficiente |
| Taxa base 1% a < 2% | +0,14% | −0,05% a +0,37% | 5,0% | 355 | não |
| Taxa base 2% a < 5% | +0,12% | +0,04% a +0,21% | 5,2% | 363 | sim |
| Taxa base ≥ 5% | +0,38% | +0,04% a +0,81% | 8,8% | 307 | sim |

São 12 recortes; algum pode parecer bom por acaso. A faixa da tese original, de 15% a 40%, **não** ficou no azul.

## Conferência feita depois do resultado
Não muda o veredito.

- **Conta refeita com código separado:** líquido e `f_meme` iguais.
- **Poucas carteiras carregam o ganho.** Sem as 5 que mais contribuem, sobra +0,07%; sem as 10, +0,04%; **sem as 20, −0,03%**. Tirar só as melhores sempre puxa para baixo, mas mostra que a folga é fina.
- **A maioria não ganha muito:** 40% das posições e 51% das carteiras terminam no azul depois dos custos.
- **Reamostrando por moeda ou por dia:** o intervalo continua acima de zero.
- **Outubro e novembro:** +0,12% e +0,20%.

## Quanto custo ainda cabe
- **Venda:** o ganho médio zera se vender a memecoin custar **3,7%**, incluindo a queda de preço até a venda. Cerca de 37% da memecoin vem de posições que voltaram com mais de metade do depósito nela, em geral depois de quedas fortes. É onde vender deve ser mais caro.
- **Rede:** zera com cerca de **0,017 SOL por posição**. O custo real, com taxas de prioridade e criação de contas, não foi medido.

## O que isso não responde
- **Se vale em outro período:** regra e amostra vieram depois do primeiro resultado. Falta testar carteiras e datas novas.
- **Se conseguiríamos copiar:** estes são LPs reais, muitos com posições de minutos.
- **Se cabe num Vault:** um capital maior dilui as próprias taxas.
- **Risco em dólar:** o resultado é em SOL.
