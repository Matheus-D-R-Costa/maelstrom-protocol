# Gate 1 Hyperliquid — relatório v2

## Correção do veredito (2026-12-18, após revisão do fundador)

**Veredito corrigido: PASSAR, com a ressalva de viés de seleção do leaderboard.** O texto abaixo é preservado como histórico, mas o critério "histórico limpo de 30 dias" estava errado: confundia cobertura completa da API (`complete_query`, sem truncamento) com exigir atividade em ≥ 29 dias (`observed_span_days`), o que reprova swing traders pacientes (ex.: `0x04c4888e…`, 205 fills, hold ~12,9 dias, `observed_span_days = 18,6`). Com `complete_query == True` e ≥ 1 fill perp: **41/50 contas** completas (meta ≥ 30) e **28** passando nos filtros estruturais (meta ≥ 10); candles 15m e funding cobrem 30 dias. O Gate 2 foi então executado e terminou **PARAR**: ver [relatório Gate 2](2026-12-18-hyperliquid-gate2-report.md).

## Veredito original (superado)

**PARAR** — após testar 50 contas, não há 30 contas com histórico observado de 30 dias nem 10 contas copiáveis sob os filtros. O Gate 2 **não foi executado**.

Não houve capital, chave privada, API paga, bot, assinatura, ordem ou coleta contínua. D-007/D-009 permanecem intactos; esta é uma triagem exploratória separada.

## Execução e orçamento

- Script: [gate1_probe.py](../../../tools/hyperliquid/gate1_probe.py), com [9 testes unitários](../../../tools/hyperliquid/test_gate1_probe.py) passando.
- 50 contas selecionadas do leaderboard público de 48.264 linhas.
- **83 requisições contabilizadas na v2** (80 na execução inicial; 3 chamadas adicionais de candles 5m para conferir a página anterior). Limite próprio: 100; nenhuma resposta 429; sem retry; sem custo.
- O script usa pausa mínima de 0,5 s e limitador de peso por minuto; `userFillsByTime` foi paginado até 3 páginas por conta dentro do teto global.
- A execução inicial teve dois bugs do próprio probe: `clean_30d` estava sendo zerado pela falta de propagação de `complete_30d`, e a paginação 5m avançava para depois da página inicial em vez de buscar candles mais antigos. Ambos foram corrigidos com testes; a classificação final foi recalculada sobre os resultados salvos, sem nova coleta de fills. O relatório anterior de 18 chamadas permanece histórico e não é o veredito desta sonda.

## Amostra populacional

O leaderboard traz `month` PnL, volume e `accountValue`; foram elegíveis contas com `accountValue >= US$ 1.000` e volume mensal > 0. A seleção aleatória estratificada, com seed fixa `20261218`, foi:

| Bucket | Contas selecionadas |
|---|---:|
| PnL positivo | 17 |
| PnL negativo | 17 |
| PnL neutro (|PnL| ≤ 1% do accountValue) | 16 |

**Viés:** o leaderboard público é uma fotografia atual de contas com destaque/atividade, não uma população point-in-time; pode incluir vaults, estratégias ou volume spot, e a seleção por PnL recente ainda carrega sobrevivência. Para um teste futuro sem esse viés, congelar a watchlist hoje e fazer forward shadow gratuito de 14–30 dias.

## Histórico de fills

Foram consultadas as 50 contas com `userFillsByTime` para os últimos 30 dias. Definição adotada:

- **consulta completa:** resposta sem erro e sem atingir o limite de 2.000 fills na última página;
- **histórico limpo de 30 dias (estrito):** consulta completa, pelo menos um fill perp e atividade observada em pelo menos 29 dias, para evitar chamar de “30 dias de histórico” uma conta com poucos dias de negociação;
- 14 dias aparecem apenas como diagnóstico secundário.

| Métrica | Resultado |
|---|---:|
| Contas tentadas | 50 |
| Consultas completas de 30 dias | 47 |
| Consultas completas com pelo menos 1 fill perp | 41 |
| Contas sem fills perp nos 30 dias | 6 |
| Paginação incompleta após 3 páginas | 3 |
| Histórico estrito de ≥29 dias observados (clean 30d) | **8** |
| Passaram aos filtros estruturais com histórico estrito | **7** |
| Diagnóstico de ≥14 dias observados | 27 |
| Passariam com ≥14 dias (não aprova 30 dias) | 19 |

Se a definição fosse apenas “consulta de 30 dias completa com pelo menos um fill”, 41 contas com fills e 28 passariam aos filtros; mas 27 dessas contas tinham menos de 29 dias de atividade observada. Para seleção/teste em janelas futuras, não tratei consulta vazia ou curta como histórico de 30 dias. Mesmo somando as 3 contas com paginação incompleta, o máximo seria 11 contas limpas, abaixo de 30.

O limite de 10.000 fills não foi observado diretamente: o máximo de 3 páginas por conta cobre no máximo 6.000 fills; 3 contas retornaram 2.000 fills em cada uma das 3 páginas e ficaram marcadas como incompletas. O teto por chamada observado foi 2.000; uma amostra inicial de `userFills` retornou 2.000 e foi marcada como `hit_2000`.

### Filtros estruturais aplicados

| Sinal | Contas |
|---|---:|
| HFT/market maker (>200 fills/dia ou hold mediano <30 min) | 4 |
| Martingale (3 adições crescentes enquanto PnL realizado <0) | 1 |
| Proxy hedger/funding-only (livro balanceado, PnL baixo, hold longo) | 3 |
| Ordem mediana compatível com mínimo de US$ 10 | 43 |
| Hold mediano ≥30 min | 35 |
| **Passaram com histórico estrito** | **7** |

Hold, martingale e hedger são estimativas/proxies por fills (`startPosition`, `side`, `sz`, tempo); não são prova de intenção, não reconciliam transferências externas e não substituem a checagem de alavancagem/estado de margem da conta. A alavancagem bruta do alvo não foi copiada nem usada como parâmetro.

## Mercado: 30 dias e paginação

- `l2Book` BTC: 200; 20 níveis de bid e 20 de ask.
- `clearinghouseState` de uma conta da amostra: 200; `marginSummary` presente, 0 posições abertas no instante.
- `userFills`: 200; amostra de 2.000 fills (limite observado).
- `candleSnapshot` 15m para BTC/ETH/SOL: 2.881 candles por ativo, cobrindo os 30 dias (**OK**).
- `candleSnapshot` 5m: primeira página de 5.000 candles cobre ~17 dias; duas páginas não recuperam os 30 dias. Três chamadas adicionais para a página anterior retornaram somente 39, 39 e 37 candles, com início em 2026-12-01, também sem cobrir 30 dias. Portanto, **5m não cobre 30 dias** no endpoint público; 15m cobre.
- `fundingHistory` BTC/ETH/SOL: 720 registros por ativo em 2 páginas, cobrindo os 30 dias (**OK**).

O critério de preços/funding de 30 dias é atendido por 15m + funding; 5m fica documentado como limitação de retenção, não como base de 30 dias.

## Por que PARAR

O limite de PASSAR exige ≥30 contas com histórico limpo de ≥30 dias e ≥10 passando aos filtros. A sonda encontrou **8 contas com histórico estrito de 30 dias** e **7 passando aos filtros**. Mesmo que as 3 contas com paginação incompleta se tornassem limpas, o máximo seria 11 contas; as 6 sem fills perp não fornecem histórico de negociação. O critério não pode ser atingido com esta população gratuita e este orçamento.

O resultado não demonstra que Hyperliquid seja inviável para copy trading; demonstra que este Gate 1 gratuito, com 50 contas e o critério conservador de 30 dias, **não passou**. Não executar Gate 2, não contratar API paga, não abrir capital e não alterar D-007.

## Evidência

- [Resumo final](2026-12-18-hyperliquid-gate1-v2/summary-final.json)
- [Contas com classificação final](2026-12-18-hyperliquid-gate1-v2/accounts-final.json)
- [Amostra](2026-12-18-hyperliquid-gate1-v2/sample.json)
- [Chamadas da execução v2](2026-12-18-hyperliquid-gate1-v2/summary.json)
- [Página anterior de candles 5m](2026-12-18-hyperliquid-gate1-v2/5m-earlier-pages.json)
- [Protocolo](../plans/2026-12-18-hyperliquid-gate1.md) e [relatório v1 histórico](2026-12-18-hyperliquid-gate1-report.md)
