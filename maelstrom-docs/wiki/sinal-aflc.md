---
titulo: "AFLC — Sinal Candidato de Acumulação"
tipo: wiki
status: draft
atualizado: 2026-12-14
decisoes: []
supersede: []
---

# AFLC — Sinal Candidato de Acumulação

AFLC propõe detectar crescimento repetido e observável de posição via swaps, antes de testar se o grafo melhora sua utilidade econômica.

**Hub:** liga carteira, inventário, profundidade e teste incremental; não é algoritmo aprovado.

## Evolução da proposta
A Rodada 2 introduziu Acumulação Fracionada Líquida com Continuidade, combinando lotes, fluxo, retenção, confluência, liquidez e toxicidade. A revisão pediu reduzir graus de liberdade e corrigir retenção baseada em estoque antigo. Na Rodada 3, Maximus propôs o núcleo A0 como primeiro candidato, mantendo extensões em ablações.

## Núcleo A0 proposto
Em janela passada `W_acum`, carteira elegível em `C(t)` realiza no mínimo `n_lotes` compras via swap e `F_quote >= F_min`, sem vendas nem transferências externas de saída na janela. A descrição usa dois lotes como mínimo estrutural ilustrativo de repetição; valores de janela, fluxo e variantes não estão calibrados.

`F_quote = soma quote gasto em compras − soma quote recebido em vendas`, com unidade e conversão definidas por ativo quote. Airdrops/transferências não são compras. Na variante com grafo, vínculos inferidos podem consolidar fluxo, evitando contagem duplicada de confluência; esse efeito precisa ser isolado experimentalmente.

Elegibilidade, corte temporal, caixa e execução não demonstram vantagem do padrão: são condições para avaliá-lo sem erro contábil ou operacional.

## Retenção revisada
Para compras B, vendas S, entradas Tin, saídas Tout e estoque inicial I0 em unidades do token:

`I_atual = I0 + B − S + Tin − Tout`

`deltaQ_mkt = B − S − Tout`

`R_ret = (B − S − Tout)/B`, somente com B positivo e dados reconciliados.

Essa proxy exclui recebimentos externos e penaliza saídas desconhecidas. Não prova posse econômica nem intenção de acumular. A fórmula anterior `I_atual/B` foi retirada pelo Maximus por aprovar venda de estoque antigo. Se houver mint/burn/extensão/evento não suportado ou divergência de inventário, classificar dado incompleto; não aprovar por um saldo aparentemente positivo.

Mudanças de cluster exigem recomputar a visão conhecida naquele instante e registrar a versão dos membros. Não retroagir vínculos descobertos depois para alterar decisões anteriores. Detalhes contábeis pertencem à [contabilidade de posições](contabilidade-posicoes.md).

## Nascimento, validade e evolução
O sinal nasce quando o processamento dos eventos disponíveis completa os predicados e a ordem proposta cabe nas restrições vigentes. TTL, venda/saída do alvo, drift, queda de profundidade ou falha técnica podem invalidá-lo. **Invalidar o sinal não cancela uma transação enviada.**

Extensões propostas, não aprovadas: normalizar fluxo por profundidade executável; permitir retenção parcial; filtro de incompatibilidade; grafo. Testar mudanças separadamente e registrar todas as variantes, não apenas as que venceram.

## Teste de valor
Comparar B1 (compra simples de carteira), B1b (mesma seleção + A0 sem grafo) e Candidato (B1b + grafo), além de B0 mercado. Mesma política comparável e limites de caixa/risco. Resultado negativo refuta a especificação testada, não toda a tese de acumulação.

## Evidência parcial de acumulação em minutos — 2026-12-14

O [teste W02–W08](../raw/processed/2026-12-14-accumulation-partial-audit.md) usa uma aproximação operacional de A0: carteiras ativas no warmup, duas compras/zero vendas em 120 s e fluxo mínimo, sem rastreamento completo de transferências externas. Não é validação da retenção AFLC completa.

Em 5 min, A0 teve mediana maior que B0/B1/FLOW nas sete janelas e mediana positiva em seis; a mediana entre janelas foi +1,8485% após DEX/impacto modelados. A média aparada foi positiva em quatro de sete, com perdas de cauda e 95 de 681 sinais com entrada/saída ausente ou último estado conhecido. O portfólio cronológico conservador foi negativo nos cenários avaliados, incluindo rede adicional zero.

Conclusão: hipótese de seleção relativa merece investigação, mas estratégia lucrativa não demonstrada. O fundador encerrou a coleta em D-006; não houve liberação de capital nem aprovação de AFLC como algoritmo definitivo.

## Fontes históricas
- [Rodada 2 — síntese](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md), respostas 9 e 11.
- [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md), Parte 0 e resposta 12; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), retenção revisada.
- [Revisões do assistente](../plans/2026-12-07-revisoes-rodadas-2-a-4.md). Sem calibração, implementação ou aprovação de parâmetros.

## Páginas relacionadas
- [Estratégia de Acumulação](estrategia-acumulacao.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Funding Graph](funding-graph.md)
- [Contabilidade de Posições e Resíduos](contabilidade-posicoes.md)
- [Ciclo de Vida e Reconciliação de Ordens](ciclo-vida-ordens.md)
