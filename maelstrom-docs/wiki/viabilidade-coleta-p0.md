---
titulo: "P0 — Viabilidade da Coleta PumpSwap"
tipo: wiki
status: active
atualizado: 2026-12-22
decisoes: [D-003, D-004]
supersede: []
---

# P0 — Viabilidade da Coleta PumpSwap

A sonda PumpSwap de 60 segundos obteve cobertura exata de assinaturas e decodificou Buy/Sell em 99,33% das invocações Pump bem-sucedidas, mas não reconstruiu a ordem exata intrasslot nem demonstrou coleta contínua gratuita com enriquecimento e SLA.

**Hub:** conecta a decisão PumpSwap à evidência experimental, à infraestrutura e ao próximo gate.

## O que foi executado

Sonda local, somente leitura, sem chave privada, transação, ordem, capital ou instância OCI. O código e os testes estão em `tools/p0_pumpswap/`; o [relatório completo](../raw/processed/2026-12-08-p0-pumpswap-resultado.md) preserva comando, método e limitações. A [sonda bruta compactada](../raw/processed/2026-12-08-p0-pumpswap-raw.json.gz) e o [resumo estruturado](../raw/processed/2026-12-08-p0-pumpswap-resultado.json) acompanham a evidência.

Programa: PumpSwap AMM, conforme D-003. Endpoints públicos da Solana.

## Resultados principais

| Dimensão | Medição |
|---|---|
| Janela | 59,924 s; slots 479.069.901–479.070.169 |
| Notificações de menção | 42.450 |
| Invocações PumpSwap | 18.601 (310,4/s) |
| Menções sem invocação | 23.849 |
| Erros nas invocações Pump | 6.898 (37,1%) |
| Bytes de notificação | 91,60 MB; ≈1,53 MB/s ou ≈132,1 GB/dia |
| Bytes de logs Pump | 67,38 MB; ≈1,12 MB/s ou ≈97,2 GB/dia |
| Buy/Sell decodificados | 6.552 Buy + 6.540 Sell |
| Sucessos com Buy/Sell | 11.624 de 11.703 (99,33%) |
| Pools e usuários vistos | 424 pools; 7.122 usuários |
| Eventos JSON por dia | ≈17,2 GB/dia com contexto, sem compressão |
| Cobertura independente | 371 transações canônicas em cinco slots; 371 observadas; 0 faltando; 0 extras |
| Ordem intrasslot | 193 inversões; ordem do WebSocket não é a canônica |
| `getTransaction` | 10/20 amostras; 10 HTTP 429 |
| `blockSubscribe` | `-32601 Method not found` |

A sonda excluiu slots de borda e comparou invocações efetivamente registradas. Instruções presentes na mensagem, mas puladas após uma falha anterior, foram excluídas. A assinatura de transação é a primeira assinatura, não assinaturas efêmeras adicionais.

## O que o evento de log contém

O PumpSwap emite `Program data` com eventos Buy/Sell contendo, entre outros campos: timestamp do evento, quantidade de base, quote relacionado, reservas da pool, taxas LP/protocolo, publicação da pool, usuário, contas de token e destinatários de taxa. Três eventos decodificados tiveram `pool` e `user` confirmados entre as contas das transações correspondentes.

Isso significa que, para swaps bem-sucedidos, os logs podem fornecer dados de fluxo e inventário sem um `getTransaction` por evento. **Não significa** que o adaptador completo de pool, LP, fee tier e reservas efetivas esteja validado. A documentação oficial afirma que eventos permitem reconstruir reservas efetivas; isso ainda precisa ser implementado e testado contra estado real.

## Limitações que não podem ser escondidas

### Ordem intrasslot

Cada slot teve cobertura exata, mas a ordem de chegada no WebSocket diferiu da ordem das transações no bloco: 193 inversões de pares nos cinco slots. `logsSubscribe` não entrega `tx_index`. Portanto, o stream permite dados por slot, mas não uma sequência exata de eventos dentro do slot. Para decisão PIT e para “quem comprou antes” no mesmo slot, isso é uma lacuna material.

### Enriquecimento HTTP

O endpoint público passou a retornar HTTP 429 após cerca de 10 `getTransaction` espaçados. Não é possível confiar nele para enriquecer dezenas de milhares de eventos por minuto.

### Taxa e armazenamento

Na taxa bruta medida, a Helius free (2 créditos por 0,1 MB; 1M/mês) cobriria ≈9,1 horas/mês. Um mês contínuo exigiria ≈79,2 milhões de créditos. A OCI de 200 GB comporta ≈11,6 dias do JSON de eventos não comprimido, ou menos de dois dias do stream bruto, sem índices/backups. A compressão não foi medida.

### Cobertura restante

79 invocações bem-sucedidas (0,67%) não tiveram Buy/Sell decodificado; 1.361 linhas de dados de programa não foram reconhecidas. Outros eventos (depósito/retirada/criação de pool) precisam ser tratados pela especificação do adaptador. As falhas podem não alterar estado, mas isso não deve ser presumido sem reconciliação.

## Interpretação do gate

| Gate | Estado |
|---|---|
| Observação de assinaturas | **Aprovado na janela curta** |
| Eventos de swap por log | **Aprovado com ressalvas** para sucessos, não para todos os tipos |
| Ordem exata intrasslot | **Reprovado na rota WebSocket** |
| Enriquecimento gratuito | **Reprovado no endpoint público testado** |
| Coleta contínua 24/7 gratuita | **Não demonstrada; impedida por quota, volume, SLA e armazenamento** |

**Decisão técnica proposta:** a rota pública serve para amostras de pesquisa de eventos com granularidade de slot, **não** para um coletor completo de produção nem para shadow. Provedores gratuitos com conta/chave não foram testados; um teste com chave pode confirmar limites, mas não elimina a falta de `tx_index` nem o volume.

Isso não refuta a estratégia. Refuta a suposição de que um free tier banca sozinho todo o dataset necessário.

## Próximos caminhos possíveis

1. **Amostra limitada sem gasto:** coletar janelas curtas, armazenar eventos decodificados e validar o adaptador; aceitar explicitamente ausência de ordem intrasslot exata.
2. **Conta gratuita com chave:** testar provedor; medir quota real e funcionalidades de streaming. A estimativa de créditos ainda limita 24/7.
3. **Pago:** pedir cotação, verificar filtros server-side e suporte a `tx_index`/ordem. R$ 500 continuam referência, não verba comprometida.
4. **Encerrar coleta contínua:** manter apenas pesquisa limitada e não avançar para shadow.

**Estado em 2026-12-08:** essas eram opções apresentadas à época. Depois foi executada a amostra limitada P0-A e houve campanhas posteriores; D-006 encerrou a campanha de acumulação sem retomada e D-007/D-009 restabeleceram o encerramento formal. Ver [decisões](../DECISIONS.md) e [amostra P0-A](amostra-p0a-pumpswap.md).

## Fonte

- [Relatório bruto](../raw/processed/2026-12-08-p0-pumpswap-resultado.md), [resumo JSON](../raw/processed/2026-12-08-p0-pumpswap-resultado.json) e [sonda bruta](../raw/processed/2026-12-08-p0-pumpswap-raw.json.gz), executados em 2026-12-08.
- [Plano da Fase 0](../plans/2026-12-08-fase-0-pumpswap.md); D-003/D-004 em [decisões](../DECISIONS.md).
- [PumpSwap README](https://raw.githubusercontent.com/pump-fun/pump-public-docs/main/docs/PUMP_SWAP_README.md), [instruções v2](https://github.com/pump-fun/pump-public-docs/blob/main/docs/instructions/PUMP_SWAP_TRADE_V2.md), [Helius pricing](https://www.helius.dev/pricing) e [Oracle Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm), consultados em 2026-12-08.

## Páginas relacionadas

- [Ingestão de Dados Solana](ingestao-dados-solana.md)
- [Infraestrutura e Custos](infraestrutura-custos.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
