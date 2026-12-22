---
titulo: "Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid

Hipótese: em vez de tentar adivinhar os melhores traders, organizar as carteiras em séries (titulares, reservas, observação e desativadas), com regras fixas de promoção e rebaixamento, para errar menos e perder menos.

**Ideia do fundador, refinada pelo assistente e registrada a pedido do fundador em 2026-12-21. Tudo nesta página é hipótese, não estratégia aprovada.** Continua dentro de D-009 (triagem gratuita, sem capital, ordens ou bot) e não altera a v5b.

## A ideia do fundador
- **Série A:** titulares que a carteira copia.
- **Série B:** reservas, prontas para subir.
- **Série C:** observação.
- **Série D:** desativadas.

Carteiras sobem e descem conforme o desempenho, e com o tempo o algoritmo erraria menos e o rendimento ficaria mais consistente.

## O que o fundador propôs sobre consistência
A consistência deveria dar pontos. O [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) mostra uma nuance: a consistência **não previu retorno maior**, mas os aprovados tiveram com mais frequência meses positivos (60–68% contra 49–61%). A hipótese refinada é que a consistência sirva para **medir risco**, não para prever lucro: ela decide quem entra e quanto peso cada um recebe, e não quem vai ganhar mais.

## Refinamentos propostos pelo assistente
1. **Consistência como medida de risco.** Trader mais volátil recebe menos peso; nenhum passa de uma fatia fixa.
2. **Rebaixamento por perda, não por ranking.** O titular só cai se perder muito, no mês ou desde que entrou, ou se deixar de passar no filtro. A hipótese é limitar exposição ao gestor; pode também retirar uma conta antes da recuperação, como observado na simulação abaixo.
3. **Permanência em vez de rodízio.** Trocar todo mês pelo ranking corre atrás de ruído ([H3 e H5](sorte-ruido-selecao-hyperliquid.md)) e aumenta custo. O titular fica enquanto não disparar uma regra.
4. **Quarentena.** Quem é rebaixado fica fora por alguns meses, para não voltar logo depois de um mês de sorte.
5. **Freio da carteira.** Num mês em que a carteira inteira perde muito, como agosto/2026, a exposição do mês seguinte cai à metade.
6. **Diversificação real (ainda não simulada).** Evitar titulares que sempre ganham e perdem juntos, medindo a correlação mensal entre eles.
7. **Como o algoritmo "melhora com o tempo": campeão e desafiante.** A regra em uso (campeã) só é trocada por uma desafiante que vença num período que **nenhuma das duas** viu antes. Sem isso, "melhorar" vira ajuste ao passado. As regras atuais e as variantes abaixo, congeladas, são avaliadas em março de 2027 nos meses de dez/2026 a fev/2027.

O que as regras não prometem: consistência maior tende a custar retorno. Regras de risco reduzem perdas, mas não criam lucro se os traders não tiverem edge.

## Regras fixadas para a simulação (registradas antes de rodar)
Simulação sem consultas novas, com as 1.970 contas do Gate v5b.
- **Decisão no fim de cada mês** de jan a out/2026, só com dados até ali. O resultado é medido no mês seguinte (fev a nov/2026).
- **Retorno copiado de uma conta no mês:** variação do PnL perp no mês dividida pelo saldo médio do mês da decisão (`forward_change`). A perda fica limitada a −100% do capital alocado; conta sem saldo no mês da decisão rende 0.
- **Pontos para subir:** `consistency_score` da v5b, entre as contas que passam na regra de consistência no mês.

**Variantes:**
- **V0 — reseleção total:** todo mês, os 10 de maior escore, com pesos iguais. É a v5b refeita todo mês.
- **V1 — séries com permanência:** começa com os 10 de maior escore. O titular é rebaixado para a Série D se perder ≥ 20% no mês, se acumular ≤ −30% desde que entrou, ou se deixar de passar na consistência. A vaga vai para a conta de maior escore fora da Série D. A quarentena na Série D dura 3 meses. Pesos iguais.
- **V2 — V1 com peso por risco:** peso proporcional a 1/desvio dos últimos 12 retornos mensais válidos, com teto de 20% por trader.
- **V3 — V2 com freio:** se a carteira perder ≥ 15% num mês, o mês seguinte usa 50% de exposição (o resto fica parado). A exposição volta a 100% depois de um mês não negativo.

**Referências:**
- **R:** 10 contas sorteadas entre as elegíveis (aprovadas e reprovadas), a cada mês, com pesos iguais; 2.000 sorteios, semente `20261221`.
- **T:** todas as aprovadas do mês, com pesos iguais.

**Medidas de fev a nov/2026:** retorno total composto, retorno médio mensal, pior mês, maior queda acumulada (*drawdown*) e meses positivos.

**Critério:**
- Uma variante é **promissora** se ficar no percentil ≥ 98,75 dos sorteios R em retorno total ou em menor *drawdown* (0,05 dividido por 4 variantes) e não ficar abaixo da mediana de R na outra medida.
- Caso contrário, **sem evidência**.

**Limitações declaradas:**
- Sem atraso de cópia, taxas, slippage nem funding.
- Supõe copiar o retorno mensal da conta na mesma proporção.
- São 10 meses, já vistos de forma agregada nos testes anteriores, num universo de sobreviventes.

O resultado é um indício, não prova; o teste limpo é o de março de 2027.

## Resultado da simulação (2026-12-21)
**Emenda feita depois de ver o resultado.** A primeira execução, com as regras acima, deu retornos de milhões por cento. São contas com saldo perp praticamente zero no mês da decisão que operam no mês seguinte; a divisão pelo saldo explode. Isso não estava previsto nas regras. Correção mínima, aplicada igualmente a todas as variantes e referências: só é copiável no mês a conta com saldo perp médio ≥ US$ 10 mil no mês da decisão, o mesmo piso da v5b. Por ser posterior ao primeiro resultado, a emenda enfraquece o valor do teste.

| Fev–nov/2026 | Retorno total | Pior mês | Maior queda | Meses positivos | Percentil vs R (total / queda) | Veredito |
|---|---|---|---|---|---|---|
| V0 reseleção total | +127% | −10,9% | −17,0% | 7 | 29 / 63 | sem evidência |
| V1 séries | +13,5% | −29,9% | −33,6% | 4 | 6 / 21 | sem evidência |
| V2 séries + peso por risco | +20,5% | −18,8% | −18,8% | 7 | 7,5 / 58,5 | sem evidência |
| V3 séries + risco + freio | igual a V2 | | | | | sem evidência |
| T todas as aprovadas | +146% | −15,3% | −15,3% | 8 | — | referência |
| R 10 sorteadas (mediana) | +249% | | −21,6% | | — | referência |

- **Nenhuma variante foi promissora.** As regras de séries foram **piores** que a reseleção simples: o rebaixamento por perda tirou 34 titulares, em geral logo antes da recuperação (V1 perdeu 29,9% em agosto e ganhou 55,1% em setembro já com outra formação).
- **O peso por risco ajudou no que prometia:** V2 teve pior mês de −18,8% contra −29,9% da V1, com o mesmo rebaixamento. Mas não ficou melhor que contas sorteadas.
- **O freio nunca disparou:** a única queda ≥ 15% da V2 foi no último mês.
- **Os retornos absolutos não valem como expectativa.** O universo foi montado com o lucro de dezembro, então quem quebrou nesses meses não está nele; a mediana de +249% das contas sorteadas mostra o tamanho desse viés.
- **O viés de sobrevivência favorece contas voláteis:** as voláteis que quebraram sumiram e as que sobreviveram aparecem com ganhos enormes. Isso pesa contra qualquer seleção por consistência neste teste. A comparação justa entre consistentes e voláteis só vem com dados que ninguém escolheu depois, ou seja, os meses futuros.

## Fonte
- Ideia do fundador e refinamentos do assistente na conversa de 2026-12-21, registrados como hipótese a pedido do fundador.
- Dados e regra de consistência do [Gate v5b](../plans/2026-12-21-hyperliquid-gate-v5b.md).

## Páginas relacionadas
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Gestão de Risco](gestao-risco.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)
