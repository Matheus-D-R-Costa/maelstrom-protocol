---
titulo: "Saídas e Desrisco"
tipo: wiki
status: draft
atualizado: 2026-12-14
decisoes: []
supersede: []
---

# Saídas e Desrisco

A saída proposta combina realização parcial, trailing stop e observação do cluster, sem depender exclusivamente da carteira copiada.

**Hub:** conecta sinais de venda à capacidade real de encerrar a exposição.

## Gatilhos sugeridos
- Venda do criador/cluster: a primeira proposta usa venda de 15%–25% dos tokens detidos por esse grupo como limiar de alerta.
- Realização parcial: vender 50% quando o preço atingir 2x.
- Trailing stop: exemplo de 25% abaixo da máxima para o saldo restante.
- Cluster exit: na proposta final, liquidar o restante se duas carteiras copiadas venderem mais de 30% das suas posições.

São exemplos diferentes da conversa, não uma política unificada já aprovada. “Supply deles” na primeira proposta precisa de denominador definido; a posição do grupo não é automaticamente o supply total do token.

## Recuperar principal não equivale a risco zero
Vender metade a 2x recupera o custo inicial apenas em uma conta bruta idealizada, com execução integral naquele preço. Taxas, slippage, tamanho, vendas anteriores e valor do SOL alteram o resultado. O saldo remanescente continua sendo patrimônio exposto a perda; a expressão “dinheiro da casa” da fonte não é uma categoria de risco do sistema.

## Condições de execução
O sinal de stop não garante preenchimento, especialmente após despejo ou retirada de liquidez. Um `min_wsol_out` protege o mínimo aceito, mas também pode fazer a venda reverter. A política de repetição, ajuste de preço, prioridade e escalonamento precisa ser definida.

No exemplo PositionGuard há venda, mas a posição armazena os valores de entrada e não apresenta contabilidade cumulativa de parciais. No exemplo SessionVault não há instrução de venda pelo bot. O ciclo operacional completo permanece aberto.

## Famílias propostas nas Rodadas 3–4
P1: venda/transferência relevante do alvo + limite de tempo. P2: redução de cluster + tempo. P3: trailing sobre valor de liquidação executável + tempo. P4: P1 com parcial. P5: primeiro gatilho entre alvo/cluster e trailing, com tempo. São candidatos de teste, não políticas aprovadas.

Comparar o mesmo conjunto de oportunidades com capital, exposição e fila equivalentes; saídas distintas podem mudar quais entradas cabem no caixa. Não forçar preenchimentos idênticos impossíveis para manter uma comparação aparente. Limites, parâmetros e número total de variantes precisam ficar registrados antes da avaliação conclusiva.

Emergências candidatas: compra preenchida após invalidação, queda de profundidade e condições técnicas. A resposta à primeira deve reconhecer a posição real, não tentar desfazer contabilmente a compra. Retries, fatiamento e incerteza dependem do [ciclo de ordens](ciclo-vida-ordens.md).

## Fatiamento e resíduo
Na Rodada 3, o exemplo perdedor força venda de 70% seguida de perda do restante. A revisão verificou que a curva suportava 100% e pediu regra explícita de impacto/slippage. Maximus reconhece o erro e passa a recomendar venda integral emergencial quando viável. A revisão mantém essa decisão como **política candidata**, não consequência universal de um cenário hipotético.

Parar retries por falta de retorno líquido não apaga tokens. Write-off, quarentena, segregação de lote e recuperação pertencem à [contabilidade de resíduos](contabilidade-posicoes.md). Liberar uma vaga operacional não devolve o capital perdido à banca.

## Diagnóstico de trajetórias W02–W08 (2026-12-14)
O [diagnóstico offline MFE/MAE](../raw/processed/2026-12-14-trajectory-audit.md) sobre 672 operações A0 (`h=300s`, `q=0,1 SOL`) mostrou limites objetivos para gatilhos simples de saída na configuração atual:
- **Trade-off de stop apertado:** nas 364 vencedoras, o MAE mediano (−2,13%) ocorre em 13,5 s e o MFE (+12,19%) em 280,6 s; stops curtos tendem a cortar vencedoras no ruído inicial.
- **Primeira venda do alvo (`P1` simples):** ocorreu em 57,9% dos trades (mediana 36,9 s) e em 67,3% das vencedoras (31,4 s); sair no próximo slot reduz perdas em 79/112 `priced_loss`, mas derruba vencedoras de +8,44% para +0,10% medianos (retorno agregado mediano −0,54%).
- **Queda ≥30% da reserva quote:** disparou em 63/672 operações, porém no próximo slot o retorno executável mediano já estava em −83,94% (−99,97% nas `last_known`), confirmando que reação off-chain após dreno abrupto chega tarde.

São achados retrospectivos, não uma política de saída aprovada; qualquer regra derivada exige validação fora da amostra em dados novos.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 21–26, 265–353, 1181 e 1227–1237. Ressalvas sobre principal e execução são análise desta ingestão.
- [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md), respostas 12–16; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), correções 1–3; [revisões do assistente](../plans/2026-12-07-revisoes-rodadas-2-a-4.md).
- [Diagnóstico de trajetórias W02–W08](../raw/processed/2026-12-14-trajectory-audit.md) e [dados JSON](../raw/processed/2026-12-14-trajectory-audit.json).

## Status D-005

A [Política de Risco D-005](../plans/2026-12-09-risk-policy.md) fixa o kill-switch e a exposição; as famílias de saída e o “teto de lucro” continuam em [pesquisa separada](../plans/2026-12-09-exit-policy.md), sem regra aprovada.

## Páginas relacionadas
- [Gestão de Risco](gestao-risco.md)
- [Funding Graph](funding-graph.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [PositionGuard](position-guard.md)
- [SessionVault](session-vault.md)
- [Ciclo de Vida e Reconciliação de Ordens](ciclo-vida-ordens.md)
- [Contabilidade de Posições e Resíduos](contabilidade-posicoes.md)
