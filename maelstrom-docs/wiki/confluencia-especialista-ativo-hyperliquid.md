---
titulo: "Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-31
decisoes: [D-057]
supersede: []
---

# Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid

Hipótese: em vez de diluir a carteira copiando dezenas de traders em tempo integral, permanecer em caixa na maior parte do tempo e operar apenas quando ocorre confluência rara de alta convicção entre contas independentes, filtrando cada trader apenas para os ativos em que ele tem histórico positivo.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-22. Não testada, não é estratégia aprovada e não autoriza coleta, bot ou capital.** Continua dentro de D-009 e não altera a v5b nem a v6.

## Relação com a v6 e com o Sinal Agregado
Esta hipótese é um refinamento seletivo de [Sinal Agregado de Contas Consistentes](sinal-agregado-hyperliquid.md). O [plano da v6](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md) propõe uma soma ponderada contínua de posições com banda de rebalanceamento; a hipótese desta página propõe entradas discretas, sem comprovação de vantagem.

## As quatro peças da ideia
1. **Confluência de contas não correlacionadas:** exigir que um número mínimo de contas filtradas (`perpAllTime` relevante e copiáveis), sem histórico habitual de operar juntas, abra posição na mesma moeda e direção dentro de uma janela curta.
2. **"Pele em jogo" (tamanho relativo ao saldo):** contar apenas entradas em que o trader alocou fração relevante do próprio `accountValue` perp, descartando ordens exploratórias pequenas.
3. **Filtro de especialista por ativo:** usar o histórico por moeda (`coin` nos fills) para que o voto de cada trader conte apenas nos ativos em que ele demonstra desempenho positivo (por exemplo, aceitar o sinal de um especialista em `HYPE` ou `BTC`, ignorando quando opera altcoins fora da sua especialidade).
4. **Filtro contrário opcional (proteção contra manada):** cruzar com [Sinal Contrário das Contas Voláteis](sinal-contrario-volateis-hyperliquid.md) para priorizar confluências em que contas alavancadas/voláteis estejam posicionadas do lado oposto, evitando entrar quando todos estão amontoados no mesmo lado.

## Limites e por que tende a perder para liquidações ou migração
- **Falsa independência:** em agosto/2026, dezenas de contas consistentes estavam vendidas ao mesmo tempo e perderam juntas (−21% na mediana mensal) quando o BTC subiu 25% ([relatório do Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)). Confluência aparente pode ser apenas reação simultânea ao mesmo gráfico ou notícia.
- **Entrada atrasada e *crowding*:** painéis públicos já monitoram grandes carteiras do leaderboard; esperar vários traders entrarem significa pagar preço pior após o movimento inicial.
- **Depende de seleção persistente:** se o filtro histórico tiver poder preditivo fraco ([Sorte e Ruído](sorte-ruido-selecao-hyperliquid.md)), combinar contas com sinal fraco continua gerando sinal fraco.
- **Baixa frequência de eventos:** por disparar apenas em convergências raras, gera poucas operações por mês e exige janelas longas para validação estatística.

## Como testar sem nova coleta imediata (não autorizado)
Se a v6 for autorizada e implantada, será preciso verificar se seus registros incluem snapshots suficientes e auditáveis de `clearinghouseState` a cada 60 s antes de afirmar que podem testar convergência. Qualquer análise futura continua subordinada às decisões vigentes, incluindo [D-057](../DECISIONS.md) (que revogou a trava "sem v7" de D-012) e D-013.

## Fonte
- Discussão entre o fundador e o assistente em 2026-12-22, expandindo [Sinal Agregado de Contas Consistentes](sinal-agregado-hyperliquid.md).

## Páginas relacionadas
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)
- [Sinal Contrário das Contas Voláteis — Hyperliquid](sinal-contrario-volateis-hyperliquid.md)
- [Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid](pos-cascata-liquidacoes-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
