---
titulo: "Escala e Monetização"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Escala e Monetização

A hipótese de escala é adaptar a estratégia à liquidez disponível e avaliar receita de software após demonstrar utilidade da operação própria.

**Hub:** visão futura, sem transformar cada hipótese em requisito inicial.

## Escada proposta por Maximus
| Banca | Universo sugerido | Tamanho citado |
|---|---|---|
| 15–150 SOL | Memecoins pós-migração; liquidez US$ 50 mil–300 mil | 0,5–3 SOL, máximo de 1,5% da liquidez |
| 150–1.500 SOL | Mid-caps, market cap US$ 3 milhões–50 milhões e liquidez acima de US$ 500 mil | 5–30 SOL, fracionados em 2–3 ordens |
| 1.500+ SOL | Large-cap memes e possível LP ativo em Meteora DLMM | 50+ SOL |

Esses números são sugestões não calibradas. O tamanho por ordem precisa respeitar capacidade e risco em cada caso; crescer a banca não comprova que outro regime terá edge.

Na Rodada 1, o próprio Maximus reconheceu a escada como complexidade prematura: microcaps, midcaps e LP concentrado são estratégias distintas, não fases automaticamente lucrativas. Recomenda validar um universo antes de expandir. A tabela preserva a hipótese histórica, não representa roadmap aprovado.

## Divergência preservada
Uma resposta diz que copy trading não escala para enriquecer sozinho; a seguinte propõe que uma estratégia multi-regime pode ultrapassar o teto anterior. O fundador confirmou o produto, não aprovou essa escada nem a conclusão financeira. São hipóteses em tensão a avaliar por dados.

Adicionar LP ativo muda o problema: além de sinal direcional, há inventário, seleção de faixa, rebalanceamento e custos. A alegação de taxas diárias elevadas não valida lucro do LP e não é requisito inicial selado.

## Monetização sugerida
Maximus propõe terminal/bot com taxa de execução de 0,5%–1%, assinatura/API de inteligência de grafos e execução como serviço. Pump.fun, Trojan, Photon e GMGN são citados como arquétipos de infraestrutura, sem pesquisa competitiva ou preços verificados nesta ingestão.

Vender software não elimina custos, responsabilidade operacional, competição ou dependência dos provedores. Operação própria, produto para terceiros e LP são escopos diferentes; nenhuma dessas expansões foi aprovada como entrega inicial.

## Dependência central
A prioridade proposta pela conversa era demonstrar um sinal útil e resultado executável. D-001 preserva a direção de produto; D-007/D-009 restabeleceram o encerramento formal, com triagem exploratória limitada. Modelo de cobrança e roadmap comercial continuam hipóteses, não autorização de construção.

A Rodada 1 propõe encerrar ou reformular a operação ao esgotar orçamento de validação ou quando a capacidade não paga custos. O segundo cérebro pede separar suspensão da pesquisa, descarte de uma estratégia e inviabilidade comercial. Um encerramento por orçamento pode ser racional sem constituir prova de inexistência de vantagem. Os limites financeiros e a decisão de encerrar não foram aprovados nesta rodada.

## Evidência de teto de capacidade em W02–W08 (2026-12-14)
A [auditoria de capacidade econômica](../raw/processed/2026-12-14-capacity-audit.md) reprecificou as 672 operações A0 em cinco tamanhos de posição (R$50 a R$5.000, câmbio hipotético R$900/SOL):
- A fração de sinais dentro de ≤1% da reserva quote cai de **99,0%** (R$50) e **86,5%** (R$500) para **55,7%** (R$1.500) e **13,7%** (R$5.000).
- O arrasto mediano de taxa+impacto sobe de **0,66%** (R$50) para **2,25%** (R$1.500, mediana geral −0,21%) e **5,80%** (R$5.000, mediana −3,01%).
- Nos 60 cenários de replay cronológico (R$500 a R$50.000), **0/60** terminaram positivos; escalar banca sem edge validado apenas amplia o prejuízo em reais.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 524–526, 1138, 1146–1189 e 1195–1255.
- [Rodada 1 recebida](../raw/processed/2026-12-07-maximus-rodada-1.md), correções e resposta 5; [devolutiva do assistente](../plans/2026-12-07-devolutiva-rodada-1-maximus.md), item 8.
- [Auditoria de capacidade econômica](../raw/processed/2026-12-14-capacity-audit.md) e [dados JSON](../raw/processed/2026-12-14-capacity-audit.json).

## Páginas relacionadas
- [Maelstrom — Produto e Escopo](produto-maelstrom.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
