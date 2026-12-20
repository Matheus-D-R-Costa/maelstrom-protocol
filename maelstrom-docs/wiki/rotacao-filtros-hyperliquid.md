---
titulo: "Rotação Contínua e Filtros Anti-Hedge — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-20
decisoes: []
supersede: []
---

# Rotação Contínua e Filtros Anti-Hedge — Hyperliquid

Princípios de perenidade, filtragem de carteiras *long/short*, *netting* de sinais opostos e aprendizados ao vivo do *forward shadow* v4 na OCI para uma eventual iteração futura.

**Hub:** conecta seleção de carteiras, validação em *shadow mode*, gestão de risco e monetização na Hyperliquid. **Proposta exploratória em draft; não altera a watchlist v4 congelada em execução na OCI nem reabre D-007/D-009.**

## Por que o produto é o motor de rotação (e não 10 carteiras fixas)
Carteiras individuais têm prazo de validade: traders sacam capital, trocam de subconta, mudam de estilo (viram HFT ou martingale) ou perdem o *edge* em novos regimes. Uma lista fixa de 10 endereços é temporária; um **motor estilo índice / multi-gestor** é perene se combinar regras frias de entrada, pausa e substituição:

- **Expulsão automática (*circuit breaker* por carteira):** pausar ou remover carteiras que ficarem inativas por X dias, estourarem fills/dia (HFT), começarem a adicionar em prejuízo (martingale) ou atingirem drawdown/stops seguidos acima do limite individual.
- **Rebalanceamento periódico (ex.: quinzenal/mensal):** re-executar o funil por consistência real nos fills (ciclos fechados, *profit factor*, estabilidade por janela), evitando rotação semanal excessiva que "compra topo e vende fundo" de traders.

## Filtros anti-hedge (aprendizado ao vivo da v4)
Nos dois primeiros dias do *forward shadow* v4 na OCI, a consulta ao vivo de `clearinghouseState` diferenciou dois casos práticos no grupo Controle:
- **Carteira *Long/Short* (Controle #4, `0x03ed2f4e…`):** abriu `SHORT UNI` enquanto mantinha +US$ 95,7 mil em longs (ETH/DeFi) contra −US$ 74,1 mil em shorts (BTC/UNI). O short em `UNI` era apenas **2,3% do livro bruto** — copiar uma perna isolada de um *pair trade* expõe o seguidor a risco direcional sem proteção.
- **Carteira direcional pura (Controle #8, `0xaf9eb4f8…`):** abriu `LONG HYPE` como única posição aberta (~2,2x efetivo), perfil limpo para copy.
- **Scalp curto (Controle #2, `0x9302d357…`):** trade de ~5,5 min em `HYPE` (+0,18% bruto) teve **metade do lucro consumida pela taxa taker** (9 bps round-trip), reforçando a exigência de *hold* longo.

**Combinação proposta para uma eventual v5 (sem mexer na v4):**
1. **Na seleção (origem):** reduzir o teto de posições simultâneas de `≤ 10` para **`≤ 2–3` posições abertas** e excluir contas com *long* e *short* simultâneos em criptos correlacionadas.
2. **Em tempo real (cinto de segurança):** consultar `clearinghouseState` (peso 2 na API) no momento do sinal e ignorar entradas quando o trader tiver passado a operar *long/short* simultâneo ou quando a nova posição representar fração minúscula (< 10–15%) do livro bruto.

## Netting, diversificação e capacidade
- **Netting de sinais opostos:** se dois traders da watchlist sinalizarem direções opostas no mesmo ativo (`LONG` e `SHORT`), o motor deve somar a exposição líquida (`+1 − 1 = 0`) em vez de abrir ambos e pagar taxa dupla.
- **Alocação por fatias (ex.: 20% por trade, máx. 4 simultâneos):** reduz volatilidade e drawdown (aumenta Sharpe) sem derrubar a expectativa média — desde que os traders não estejam concentrados no mesmo ativo.
- **Teto de capacidade (*crowding*):** em TVL alto, entradas simultâneas em altcoins menores geram *slippage* próprio no `l2Book`, exigindo teto de TVL ou fatiamento de ordem.

## Diagnóstico histórico (`portfolio allTime`) dos 10 do Principal
Consulta exploratória em 2026-12-20 ao histórico de 1,1 a 3,1 anos dos 10 traders do Principal (mistura spot + perps; contém viés de sobrevivência):
- **Consistência:** 160 meses positivos contra 94 negativos (**~63%** no verde), com mediana mensal de **+5,97% a.m.** (PnL mensal ÷ `accountValue` médio do mês) — valor bruto *deles*, não projeção líquida do seguidor.
- **Correlação alta e concentração em `HYPE`:** 9/10 operam `HYPE`; em 2026-08, 10/10 fecharam positivos e em 2026-10, 7/10 fecharam negativos juntos. Em iterações futuras, diversificar ativos/estilos reduz o risco de queda sincronizada.

## Fonte
- Observações operacionais do *forward shadow* v4 na OCI e consultas públicas em 2026-12-19/20: [síntese da conversa](../raw/processed/2026-12-20-conversa-hyperliquid-vault-defi-rotacao.md).
- Contexto da watchlist congelada: [relatório v4](../raw/processed/2026-12-18-hyperliquid-shadow-select-report-v4.md) e [guia de deploy OCI](../plans/2026-12-18-hyperliquid-shadow-oci-deploy.md).

## Páginas relacionadas
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Gestão de Risco](gestao-risco.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Execução e Liquidez](execucao-liquidez.md)
