---
titulo: "P0-A — Amostra Limitada de Eventos PumpSwap"
tipo: wiki
status: active
atualizado: 2026-12-22
decisoes: [D-003, D-004]
supersede: []
---

# P0-A — Amostra Limitada de Eventos PumpSwap

A amostra validou coleta curta, decodificação de Buy/Sell/Create/Withdraw, reconstrução de 450 pools e igualdade exata de reservas contra vaults em 4 de 4 transações verificadas, sem demonstrar coleta contínua nem ordem intrasslot exata.

**Hub:** registra a amostra e o adaptador que sustentarão o primeiro experimento offline.

## Execução

Uma janela de 60 segundos foi executada localmente, somente leitura, com teto de registros e sem salvar o stream bruto. Consumo:

- **65,57 s** de processo;
- **85,1 MB** recebidos (72,8 MB WebSocket + 12,3 MB HTTP);
- **9 chamadas HTTP**;
- **3,69 MB** de eventos comprimidos;
- nenhum capital, transação ou OCI.

Uma tentativa de 180 s foi encerrada pelo servidor após **39,21 s** com erro de protocolo. O endpoint público não é confiável para coleta contínua.

## Conteúdo da amostra

| Classe | Registros |
|---|---:|
| Buy | 6.208 |
| Sell | 5.729 |
| CreatePool | 2 |
| Withdraw | 1 |
| Outros eventos Pump | 308 |
| **Total** | **12.248** |

Entre **10.855** invocações Pump bem-sucedidas, **10.850 (99,954%)** tiveram evento. A amostra viu 451 pools e 7.361 usuários.

O coletor agora só atribui `Program data` ao PumpSwap quando ele é o programa mais interno na pilha de logs. A amostra anterior continha um “DepositEvent” falso, emitido por outro programa; ele foi removido da evidência. Nenhum DepositEvent real do PumpSwap apareceu nesta janela.

## Cobertura e ordem

Cinco slots internos foram comparados a blocos:

- **247 de 247** assinaturas observadas;
- **0 faltantes e 0 extras**;
- **106 inversões** de ordem;
- `tx_index` ausente no WebSocket.

O stream é utilizável em granularidade de slot, mas não prova sequência intrasslot.

## Adaptador e vaults

`tools/p0_pumpswap/adapter.py` executou offline:

- **11.937** Buy/Sell, **2** CreatePool e **1** Withdraw decodificados;
- **450 pools** com reservas;
- **5.967 carteiras** com fluxos;
- **11.299 transições** verificadas, com **2 divergências (0,0177%)**;
- **0 erros de decodificação**.

As reservas do evento são **pré-trade**; a verificação usa o delta do evento anterior e exclui transações revertidas.

A validação contra o estado real usou a conta da pool para obter as vaults e `preTokenBalances` da transação original:

- **3/3** eventos Buy/Sell com reservas base e quote exatas;
- **1/1** Withdraw com reservas exatas;
- **4/4** no total.

## Limitações

- Sem ordem intrasslot exata.
- Sem DepositEvent real do PumpSwap na amostra.
- Eventos auxiliares de boost/taxas/volume foram catalogados, mas não aplicados ao estado.
- Fluxos de carteiras não são PnL nem saldo completo; são fluxos observados desde o primeiro evento da amostra.
- A leitura da conta da pool para descobrir vaults é do estado atual; a comparação de reservas usa o snapshot histórico da transação.
- O endpoint público derrubou uma janela maior; coleta contínua permanece não validada.

## Harness e próximo gate

O harness B0/B1/B1b foi executado offline sobre a amostra. Ele validou o pipeline e mostrou que B1b só teve média positiva antes de custos, com resultado concentrado em poucos trades; com 100 bps ilustrativos, ficou negativo. Ver [Harness B0/B1/B1b](harness-b0-b1b-pumpswap.md).

**Próximo gate proposto em 2026-12-08:** obter mais janelas sem alterar o harness. Depois foram realizadas campanhas e auditorias; D-006 encerrou a campanha de acumulação sem retomada e D-007/D-009 restabeleceram o encerramento formal. Deposit real e eventos auxiliares continuam limites da amostra. Nenhum capital foi usado nesta execução.

## Fonte

- [Relatório da amostra](../raw/processed/2026-12-08-p0a-pumpswap-resultado.md).
- [Eventos gzip](../raw/processed/2026-12-08-p0a-pumpswap-events.jsonl.gz), SHA-256 `b91dc04b8eefdfe3d356c02f035db2b912c8b874de36c6e36292d41f9bfdeb8b`.
- [Resumo do adaptador](../raw/processed/2026-12-08-p0a-adapter-summary.json).
- [Vault check Buy/Sell](../raw/processed/2026-12-08-p0a-vault-check-buysell.json) e [Withdraw](../raw/processed/2026-12-08-p0a-vault-check-withdraw.json).
- [Plano](../plans/2026-12-08-fase-0-pumpswap.md); D-003/D-004 em [decisões](../DECISIONS.md).

## Páginas relacionadas

- [P0 — Viabilidade da Coleta PumpSwap](viabilidade-coleta-p0.md)
- [Ingestão de Dados Solana](ingestao-dados-solana.md)
- [Infraestrutura e Custos](infraestrutura-custos.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
