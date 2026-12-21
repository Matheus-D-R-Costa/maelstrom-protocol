---
titulo: "Troca de Carteiras e Traders que Somem — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-21
decisoes: []
supersede: []
---

# Troca de Carteiras e Traders que Somem — Hyperliquid

Hipótese: parte dos bons traders saca o dinheiro e passa a operar em outra carteira; isso tira traders bons do alcance da seleção e faz o *shadow* perder traders sem aviso.

**Hipótese levantada pelo fundador e detalhada pelo assistente, registrada a pedido do fundador em 2026-12-21. Não testada.** Nenhuma decisão selada é implementada aqui; continua dentro de D-009.

## O que acontece com quem troca de carteira
- **Carteira antiga:** o PnL para de mudar. Nos testes do [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) ela conta como ~0% depois do saque, não como perda, porque a métrica usa o histórico de PnL e não o saldo.
- **Carteira nova:** começa sem histórico e só entra depois de acumular os meses mínimos: 3 no teste "como era na data", 12 na regra de consistência.

## Efeitos esperados
1. **A seleção favorece quem não troca de carteira.** A regra de consistência da v5b exige 12 meses completos na mesma carteira. Um trader bom que troca a cada poucos meses, por privacidade ou para não ser copiado, nunca passa. A v5b só vê os traders bons que ficam num endereço, e não se sabe quantos ficam de fora.
2. **Na cópia ao vivo, o trader some sem aviso.** A carteira copiada só para de operar; o *shadow* não falha, apenas fica sem sinais daquele trader. Pode explicar parte de um Principal parado, sem evidência por enquanto.
3. **A contagem de contas "mortas" mistura dois casos:** quem quebrou e quem sacou e saiu. Os retornos não são afetados, mas a fração de "mortas" superestima as quebras.

## Como detectar (não autorizado)
- **Separar quebra de saque:** conta morta com prejuízo grande quebrou; conta morta com PnL estável ou positivo sacou. É um diagnóstico barato, com os dados já coletados, previsto para o relatório do universo "como era na data" e declarado como acréscimo posterior ao desenho.
- **Ligar a carteira antiga à nova:** pelos registros de saques, depósitos e transferências de cada conta (`userNonFundingLedgerUpdates`). Transferências internas da Hyperliquid mostram o destino; saques para a blockchain vão para um endereço externo, que pode ou não ser do mesmo dono. É a ideia do [grafo de financiamento](funding-graph.md), pensado para a Solana, aplicada à Hyperliquid. Exige consultas novas.
- **Monitorar a v5b:** um trader do Principal sem atividade por várias semanas, com saque registrado, é candidato a ter migrado.

## O que mudaria se for comum
- **A seleção exigiria ligar carteiras do mesmo dono** antes de contar o histórico, ou aceitaria históricos mais curtos com mais incerteza.
- **O motor precisaria tratar trader sumido como vaga aberta,** não como trader ativo sem posição.

## Fonte
- Pergunta do fundador em 2026-12-21 sobre traders que "sacam o dinheiro e somem, trocam de carteira", e explicação do assistente, registradas como hipótese a pedido do fundador.

## Páginas relacionadas
- [Funding Graph](funding-graph.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)

**Primeira medida (2026-12-21):** entre contas elegíveis que morreram até dezembro, cerca de um terço quebrou (perda ≥ 50% do saldo do corte) e dois terços saíram sem perda grande, compatível com saque ou troca de carteira. Isso não prova migração: só mostra que a maioria das contas "mortas" não morreu por perda. Ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).
