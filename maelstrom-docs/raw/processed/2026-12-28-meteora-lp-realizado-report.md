# LP só com SOL na Meteora: resultado realizado (D-041, Passo 2) — SEGUE

**Data:** 2026-12-28. **Plano e regra:** [LP só com SOL na Meteora](../../plans/2026-12-28-meteora-lp-realizado.md). **Script:** [`lp_realized.py`](../../../tools/meteora/lp_realized.py), sem mudança nas regras desde a publicação. **Resultado completo:** [`result.json`](2026-12-28-meteora-lp-realizado/result.json).

**Veredito pela regra: SEGUE.** Os LPs sorteados terminaram com **+0,26% de SOL por SOL depositado**, com intervalo de 95% de +0,17% a +0,38%.

**SEGUE não é PASSAR.** Esse número não desconta a venda da memecoin sacada nem as taxas de rede. A margem é pequena, e esses custos podem consumi-la inteira. O Passo 3 não está autorizado; a decisão volta ao fundador.

## Amostra
| | Medido | Mínimo |
|---|---|---|
| Carteiras elegíveis | 364 | 200 |
| Moedas | 1.200 | 100 |
| Posições | 78.229, das quais 12 ainda abertas | — |
| Criações sorteadas conferidas | 1.517 de 1.520: 446 elegíveis, 1.071 inelegíveis | — |

- **Fim da coleta:** o teto de 20 mil consultas à Meteora acabou às 19h11, com 8.512 dos 10 mil blocos lidos. O plano previa esse caso: vale o que foi lido na ordem do sorteio.
- **Falhas:** 7 blocos sem dado e nenhuma carteira perdida. Não houve HTTP 429 na última tentativa.
- **320 carteiras tinham mais de 40 pools** e foram lidas por amostra, com o peso corrigido.

## De onde vem o resultado
| Parte | % do depósito |
|---|---|
| Taxas recebidas | +1,29% |
| Perda de preço | −1,03% |
| **Saldo** | **+0,26%** |

- **A posição típica quase empata:** a mediana é +0,04% do depósito.
- **No azul:** 68% das posições e 71% das carteiras.

| Recorte previsto no plano | Resultado | Intervalo de 95% |
|---|---|---|
| Sem as 1% maiores posições | +0,25% | +0,15% a +0,39% |
| Faixa de 15% a 40% de profundidade | +0,39% | +0,08% a +0,81% |
| Outubro | +0,23% | +0,15% a +0,32% |
| Novembro | +0,32% | +0,14% a +0,59% |

## Diagnóstico: grupos definidos em outubro, medidos em novembro
| Grupo | Carteiras | Resultado | Intervalo de 95% | No azul? |
|---|---|---|---|---|
| G1: recorrente e ativo | 249 | +0,34% | +0,15% a +0,63% | sim |
| G2: G1 que ganhou em outubro | 186 | +0,42% | +0,22% a +0,79% | sim |
| G3: demais | 40 | +0,21% | −0,20% a +0,72% | não |

Quem ganhou em outubro continuou ganhando em novembro, **na mesma medida sem custos**. Os intervalos se sobrepõem: isso não prova que G2 seja melhor que os outros. A tabela por duração da própria posição está no `result.json` e é circular.

## Conferência feita depois do resultado
Não muda o veredito.

- **Conta refeita com código separado:** +0,2606%, igual.
- **Só as posições sorteadas, sem pesos nem cortes:** +0,14%, com intervalo de −0,61% a +0,72%. São 377 posições; não contradiz o resultado, mas sozinho não o confirma.
- **Reamostrando por moeda ou por dia:** o intervalo continua acima de zero (+0,18% a +0,34% nos dois).
- **Concentração:** sem as 20 carteiras que mais contribuem para o ganho, o resultado cai para +0,10%.
- **Taxa de rede:** um custo hipotético de 0,005 SOL por posição reduziria o resultado para +0,20%. Sozinha, não o elimina.

## O que falta descontar
**A venda da memecoin é o ponto que decide.** Quando o preço cai dentro da faixa, o LP sai com memecoin, e a API a avalia pelo preço de mercado, como se vender fosse grátis. Se a venda custar 1% do valor vendido, basta que **26% do depósito** volte em memecoin para o ganho ir a zero. Com custo de 2%, bastam 13%.

**Essa fração não foi medida.** O script guardou resultado, taxas e depósito, mas não a divisão dos saques entre SOL e memecoin.

## Se isso serviria para um Vault
- **Posições rápidas e pequenas:** metade fecha em até cerca de 14 minutos, e o depósito mediano é de 3,5 SOL.
- **Escala incerta:** a carteira mediana da amostra ganhou cerca de 1,6 SOL por mês, e a maior, cerca de 439 SOL, antes desses custos. São estimativas, e a amostra favorece carteiras muito ativas.
- **Capital maior dilui as próprias taxas.** Este teste não mede isso.
- **LPs reais não são o robô ideal,** e copiar os melhores não foi testado.

## Limites
São dois meses de um mercado só. Uma pessoa pode ter várias carteiras, o que deixa o intervalo estreito demais. O resultado é em SOL e não inclui a variação do SOL em dólar.
