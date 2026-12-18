---
titulo: "Contabilidade de Posições e Resíduos"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: []
supersede: []
---

# Contabilidade de Posições e Resíduos

Separar fluxos, estoque físico e valoração impede que transferências, perdas ilíquidas ou recuperações fabriquem lucro ou caixa disponível.

**Hub:** proposta contábil das Rodadas 2–4, ainda sem implementação.

## Três medidas diferentes
1. PnL histórico do alvo, calculado apenas com dados disponíveis no instante: característica candidata, não nosso retorno.
2. Resultado executável do seguidor, com seu atraso, tamanho, saídas e custos.
3. Resultado condicionado ao evento AFLC, incluindo todos os qualificadores e não só os vencedores.

## Livro de lotes e inventário
Maximus propõe ciclo por autoridade/cluster e mint, base por custo médio ponderado em quote (FIFO como alternativa ainda aberta), vendas parciais e poeira explicitamente tratadas. Para cada posição, manter estoque inicial, compras, vendas, transferências e saldo reconciliado. Múltiplas ATAs do mesmo titular não são trades independentes.

Recebimento sem swap recebe proveniência incerta (`unpriced_inflow`); não inventar custo de compra zero para produzir ROI infinito. Saída para destino desconhecido (`transferred_out_unknown`) é limite de rastreamento, não lucro nem perda integral comprovada. Preservar custo/quantidade transferidos e reportar a opacidade; não deixar a ausência de desfecho melhorar artificialmente o histórico da carteira.

Cluster é inferência versionada, não proprietário jurídico comprovado. Consolidação contábil e decisão do sinal dependem da visão conhecida no instante, sem informações futuras.

## Fluxos do seguidor
Para um ciclo completo, registrar entrada bruta, taxas efetivamente pagas em cada tentativa, tokens líquidos, saídas brutas parciais, custos de saída e eventual recuperação. Na convenção proposta:

`r_net_SOL = (soma saídas brutas − custos de saída)/(soma entradas de swap + custos de entrada) − 1`.

Essa razão descreve um ciclo e seu denominador; não substitui retorno de portfólio ao longo do tempo, OPEX ou tratamento de aportes/retiradas. PnL em moeda de referência usa o câmbio de cada fluxo, com fonte e granularidade declaradas. Não tratar SOL/USDC automaticamente como USD exato sem hipótese de referência.

## Posições abertas e write-off
- Em avaliação com fim definido, posições abertas não somem da amostra: usar convenção explícita de liquidação executável no horizonte e reportar a fração encerrada sinteticamente.
- Write-off pode marcar saldo sem saída a zero **como convenção conservadora**, com instante e motivo. Não prova perda economicamente irreversível.
- Tokens remanescentes ficam em `residual_holdings`, reconciliados com a blockchain. Fechar o livro ativo não apaga custódia.
- Reentrada exige quarentena/segregação de lotes ou isolamento do resíduo, para uma venda não misturar posições antigas e novas.
- Recuperação posterior entra como `post_writeoff_recovery` na data efetiva, sem reescrever a perda histórica.
- Liberar uma vaga de Kmax não devolve principal perdido ao caixa. Separar slots operacionais, patrimônio, caixa e saldo físico.

## Custos que não podem desaparecer
Falha incluída pode cobrar fee mesmo sem swap; envio não incluído e rejeição de preflight são casos diferentes. Tips dependem do mecanismo de envio e evidência efetiva. Rent pode ficar imobilizado, inclusive em conta com resíduo que não pode ser fechada. Compromisso de capital em ordem incerta deve aparecer na simulação de fila.

## Fonte
- [Rodada 2 — síntese](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md), resposta 7.
- [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md), respostas 12, 15 e 16; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), Parte 0.
- [Revisões do assistente](../plans/2026-12-07-revisoes-rodadas-2-a-4.md). Regras, nomes de campos e convenções continuam propostas; não são tratamento fiscal aprovado.

## Páginas relacionadas
- [AFLC — Sinal Candidato de Acumulação](sinal-aflc.md)
- [Ciclo de Vida e Reconciliação de Ordens](ciclo-vida-ordens.md)
- [Saídas e Desrisco](saidas-desrisco.md)
- [Gestão de Risco](gestao-risco.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
