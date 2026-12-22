---
titulo: "Ingestão de Dados Solana"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Ingestão de Dados Solana

O pipeline proposto observa eventos Solana e reconstrói contas e swaps para alimentar grafos, sinais e acompanhamento de posições.

**Hub:** dados incompletos afetam tanto a descoberta quanto a gestão das saídas.

## Entrada proposta
Yellowstone gRPC/Geyser ou LaserStream, com assinaturas filtradas para programas/contas relevantes. Pump.fun, PumpSwap, Raydium e Meteora aparecem na proposta, mas o conjunto inicial depende do universo de negociação que for escolhido.

A fonte exige resolver Address Lookup Tables nas versioned transactions, para não perder contas referenciadas indiretamente. O decodificador precisa conhecer as instruções e contas dos programas efetivamente suportados; receber bytes não basta para interpretar uma compra, uma transferência ou uma venda.

## Responsabilidades por definir
- Escolher compromisso/finalidade dos eventos e como tratar eventos que não se confirmam.
- Recuperar continuidade após desconexão, evitando sinais repetidos e lacunas silenciosas.
- Manter contexto de pools, mints e contas necessário à simulação.
- Guardar momento observado e slot para medir o atraso do sinal e da execução.

Esses pontos são lacunas de especificação identificadas nesta ingestão. A fonte menciona reconexão e compras duplicadas, mas não fornece um pipeline off-chain implementado nem um protocolo completo de recuperação.

## Dataset delimitado proposto nas Rodadas 2–4
Coletar ciclo de vida e transações das pools do universo PIT, incluindo mortos/drenados, e histórico sob demanda de carteiras candidatas. Preservar assinatura, ordenação, instruções/inner, erros, fees, saldos, estado/versão do programa, parâmetros e mutações de taxa/LP/Mint. Não pressupor rede inteira nem histórico completo gratuito.

Resolver ALTs com endereços da execução histórica (`meta.loadedAddresses`, quando disponível na resposta escolhida) ou estado histórico correspondente, não com a tabela atual. A cobertura depende do endpoint/formato e programa suportados; não afirmar completude sem verificar.

Separar falhas incluídas, rejeição de preflight e transações nunca incluídas: os dois últimos casos não são recuperados integralmente só pelo ledger. Para CLMM/DLMM, snapshots/atualizações de ticks/bins e estado completo exigem escopo e custo próprios; saldos de vault não garantem fidelidade universal.

## Informação disponível e replay
O corte combina ordem causal e recebimento/processamento até a decisão. Pode incluir eventos anteriores do mesmo slot já conhecidos; não usar snapshot final com eventos ainda futuros para o sistema. Em histórico sem horário de chegada, atrasos são hipóteses a estressar.

Live deve registrar recebimento, decisão, envio, contexto/ordem da cadeia e atualizações de confirmação. Relógio monotônico mede durações locais; para correlação entre máquinas/eventos externos, registrar referência UTC/sincronização e incerteza, sem presumir uma origem monotônica compartilhada.

O canário de prefixo proposto compara decisões até o corte sob mesmo estado inicial, configuração e modelo de observação. Replay do shadow precisa de ordem/tempos de chegada e temporizadores, não apenas blocos finais. Dados incompletos devem bloquear o sinal afetado e aparecer no relatório de cobertura, sem seleção silenciosa apenas dos eventos fáceis de decodificar.

## Fase 0 aprovada — sonda PumpSwap

A coleta inicial investigará o PumpSwap AMM (`pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA`) em todas as pools elegíveis point-in-time, conforme D-003. Antes de um coletor longo, a [sonda P0](../plans/2026-12-08-fase-0-pumpswap.md) mede assinaturas via `logsSubscribe`, enriquecimento via `getTransaction` e cobertura contra blocos amostrados.

`logsSubscribe` emite assinatura, erro e logs; não substitui metadados completos, instruções internas e saldos. `blockSubscribe` é instável e depende de configuração do nó. A P0 deve registrar explicitamente qual método cada endpoint oferece e onde há lacuna — não presumir que “free” entregue o necessário.

Informação disponível deve ser julgada por endpoint e por programa suportado. `getBlock` com `transactionDetails: full` e versão máxima `1` é uma rota de conferência amostral, mas limites de taxa, profundidade e disponibilidade do RPC público precisam ser medidos. A P0 não valida 24/7 nem prova cobertura futura.

## Resultado da P0 — 2026-12-08

A sonda obteve cobertura exata em cinco slots internos (371 de 371 invocações Pump), mas mostrou que **`mentions` no `logsSubscribe` não equivale a invocação**: 23.849 notificações apenas referenciavam o programa. O evento Pump precisa ser reconhecido pelo log real.

Os eventos `Program data` contêm Buy/Sell com usuário, pool, valores, reservas e taxas; 99,33% das invocações Pump bem-sucedidas tiveram evento decodificável. Isso reduz a dependência de `getTransaction` para swaps bem-sucedidos. Entretanto, `logsSubscribe` não fornece `tx_index`: nos cinco slots conferidos houve ordem diferente do bloco, com 193 inversões de pares. O stream não sustenta ordem intrasslot exata.

O endpoint público também recusou `getTransaction` com HTTP 429 após ~10 amostras, e `blockSubscribe` não está disponível (`-32601`). A stream bruta medida foi ≈132,1 GB/dia; etapas de swap decodificadas ocupariam ≈17,2 GB/dia em JSON sem compressão. A rota gratuita testada serve para amostras e validação do adaptador, **não** para coleta contínua completa.

Ver [P0 — Viabilidade da Coleta PumpSwap](viabilidade-coleta-p0.md) e o [relatório](../raw/processed/2026-12-08-p0-pumpswap-resultado.md).

## Conexões importantes
Uma PDA anti-compra duplicada protege uma posição em condições específicas; não recupera dados perdidos nem torna a ingestão confiável. O grafo exige histórico e critérios de inferência, enquanto o stream atende ao acompanhamento recente: contratar um stream não resolve automaticamente o histórico.

Os programas ilustrativos on-chain não fazem análise de grafos nem garantem antecipação ao alvo. O tipo de feed e a latência observada precisam ser medidos, não deduzidos do nome do provedor.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 19, 35, 515–518 e 540–549. Lacunas operacionais acima são análise documental desta ingestão.
- [Rodada 2 — síntese](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md), convenções/população; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), resposta 17; [revisões](../plans/2026-12-07-revisoes-rodadas-2-a-4.md), R4-05/R4-06. Especificações e custos ainda não validados.
- [Solana — logsSubscribe](https://solana.com/docs/rpc/websocket/logssubscribe), [blockSubscribe](https://solana.com/docs/rpc/websocket/blocksubscribe) e [getBlock](https://solana.com/docs/rpc/http/getblock), consultados em 2026-12-08 para desenhar a sonda; não comprovam cobertura do free tier.
- [PumpSwap README](https://raw.githubusercontent.com/pump-fun/pump-public-docs/main/docs/PUMP_SWAP_README.md) e [instruções v2](https://github.com/pump-fun/pump-public-docs/blob/main/docs/instructions/PUMP_SWAP_TRADE_V2.md), consultados para reconhecer estado e taxas. Posteriormente, um adaptador offline foi implementado e avaliado na [amostra P0-A](amostra-p0a-pumpswap.md); isso não prova cobertura completa de todos os eventos.

## Páginas relacionadas
- [Funding Graph](funding-graph.md)
- [Arquitetura do Sistema](arquitetura-sistema.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Infraestrutura e Custos](infraestrutura-custos.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Simulação Contrafactual de Execução](simulacao-contrafactual.md)
- [Ciclo de Vida e Reconciliação de Ordens](ciclo-vida-ordens.md)
