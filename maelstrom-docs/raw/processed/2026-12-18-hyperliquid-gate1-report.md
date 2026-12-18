# Gate 1 Hyperliquid — sonda gratuita

## Veredito

**INCONCLUSIVO — parar antes do Gate 2.** A API pública respondeu sem 429 nas chamadas feitas e há um arquivo público de população, mas a sonda não recuperou histórico de ≥30 traders nem aplicou os filtros de copiabilidade a uma população point-in-time. Portanto, não há base para PASSAR no Gate 1.

Não houve capital, chave privada, API paga, bot, assinatura, ordem ou coleta contínua. D-007/D-009 permanecem sem alteração; isto é uma triagem exploratória separada.

## Orçamento e chamadas

- Horário: 2026-12-18, ~16:50–17:01 UTC.
- **18 chamadas/requisições públicas contabilizadas**, abaixo do teto próprio de 40; **nenhum HTTP 429**, sem retry e sem custo.
- 3 chamadas preliminares de descoberta (`meta` 200, tentativa de `vaults` 422, tentativa de `leaderboard` 422) ocorreram antes do protocolo e sem espaçamento; estão no orçamento e não foram usadas como prova de cobertura.
- 15 chamadas posteriores: 1 download do leaderboard público + 7 `POST /info` cuja resposta foi descartada por erro de parser do assistente (status 200) + 7 `POST /info` com parser corrigido.
- Evidência: [leaderboard-summary.json](2026-12-18-hyperliquid-gate1/leaderboard-summary.json), [api-probe-1.json](2026-12-18-hyperliquid-gate1/api-probe-1.json) (chamadas com parsing inválido) e [api-probe-2.json](2026-12-18-hyperliquid-gate1/api-probe-2.json) (respostas válidas).

## Fonte pública: disponibilidade observada

| Método/rota | Resultado observado |
|---|---|
| `POST /info` `l2Book` BTC | 200; `l2Book` com 20 níveis de bid e 20 de ask. |
| `POST /info` `candleSnapshot` BTC 1m, intervalo pedido de 30 dias | 200; 5.000 candles, cobrindo ~3,5 dias (2026-12-15 a 2026-12-18). O limite de 5.000 candles exige paginação para 30 dias. |
| `POST /info` `candleSnapshot` BTC 5m, intervalo pedido de 30 dias | 200; 5.000 candles, cobrindo ~17,4 dias (2026-12-01 a 2026-12-18). Ainda exige paginação para 30 dias. |
| `POST /info` `fundingHistory` BTC, 30 dias | 200; 500 registros, cobrindo ~20,8 dias. Não cobre 30 dias em uma resposta. |
| `POST /info` `clearinghouseState` de uma conta do topo do leaderboard | 200; margem, valor de conta e `assetPositions` disponíveis; amostra tinha 0 posições abertas no instante. |
| `POST /info` `userFills` da mesma conta | 200; 742 fills; não atingiu o teto documentado de 2.000. |
| `POST /info` `userFillsByTime` da mesma conta, janela de 30 dias | 200; 623 fills; não atingiu o teto de 2.000, mas foi **uma única conta**. |
| `GET https://stats-data.hyperliquid.xyz/Mainnet/leaderboard` | 200; 48.264 linhas; foram extraídos 100 endereços ordenados por PnL de 30 dias para a amostra populacional, sem baixar nem guardar o arquivo integral. |
| `POST /info` tipos `vaults` e `leaderboard` | 422; não são tipos documentados do `/info`. A rota de população usada foi o arquivo público do host `stats-data`. |

A documentação oficial consultada informa que `userFills` retorna até 2.000 fills, `userFillsByTime` até 2.000 por chamada e apenas os 10.000 mais recentes, `candleSnapshot` mantém 5.000 candles e o limite por IP é 1.200 de peso/minuto. A existência das rotas foi confirmada na amostra; a cobertura de 30 dias não.

## População e viés

O arquivo público do leaderboard trouxe 48.264 linhas e permitiu selecionar 100 endereços, mas essa amostra foi ordenada por PnL de 30 dias e representa, no máximo, uma população de **vencedores atuais**. O arquivo inclui diversas contas (possivelmente vaults, estratégias e spot) e não fornece uma população point-in-time limpa. Não foi possível, no orçamento, selecionar 30 traders, recuperar seus históricos completos e provar que ≥10 passam pelos filtros estruturais de copiabilidade.

Um forward shadow gratuito com watchlist congelada hoje seria necessário para eliminar esse viés; ele ainda não foi executado.

## Por que não passou

1. A sonda validou que os endpoints essenciais de mercado e de usuário respondem sem chave e sem erro, mas testou `userFillsByTime` em **uma única conta** do topo do leaderboard.
2. Candle de 1m, candle de 5m e `fundingHistory` não cobrem 30 dias em uma única chamada; a paginação necessária para 30 dias não foi executada até o fim.
3. Não foram recuperados históricos de ≥30 traders com ≥30 dias (nem 14+14 dias) para demonstrar a cobertura exigida.
4. Não foram aplicados os filtros de HFT/market maker, martingale, hedger/funding-only e compatibilidade com banca pequena em população suficiente; o limite de PnL do leaderboard não é filtro de copiabilidade.
5. A amostra do leaderboard é enviesada por sobrevivência/seleção e não é point-in-time.

## Consequência operacional

**Gate 2 não foi iniciado.** O próximo passo, se houver autorização futura, seria uma sonda maior do Gate 1: paginar candles/funding para 30 dias, selecionar uma população point-in-time (ou congelar forward shadow) e testar pelo menos 30 traders. Isso exigiria orçamento e desenho explícitos; não autoriza API paga, capital nem reabertura de D-007.
