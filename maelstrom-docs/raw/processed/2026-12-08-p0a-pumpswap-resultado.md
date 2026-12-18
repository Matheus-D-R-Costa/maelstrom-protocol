# P0-A — Amostra Limitada PumpSwap (2026-12-08)

## Proveniência e escopo

Execução local, somente leitura, da Opção A aprovada pelo fundador. Nenhuma chave privada, transação, ordem, capital ou instância OCI foi usada. O objetivo foi capturar uma amostra curta de baixo consumo, validar o adaptador offline e comparar reservas com vaults — não provar lucro nem operar continuamente.

- Eventos: [2026-12-08-p0a-pumpswap-events.jsonl.gz](2026-12-08-p0a-pumpswap-events.jsonl.gz) — SHA-256 `b91dc04b8eefdfe3d356c02f035db2b912c8b874de36c6e36292d41f9bfdeb8b`.
- Resultado da coleta: [2026-12-08-p0a-pumpswap-resultado.json](2026-12-08-p0a-pumpswap-resultado.json).
- Resumo do adaptador: [2026-12-08-p0a-adapter-summary.json](2026-12-08-p0a-adapter-summary.json).
- Validação Buy/Sell contra vaults: [2026-12-08-p0a-vault-check-buysell.json](2026-12-08-p0a-vault-check-buysell.json).
- Validação Withdraw contra vaults: [2026-12-08-p0a-vault-check-withdraw.json](2026-12-08-p0a-vault-check-withdraw.json).
- Código: `tools/p0_pumpswap/`; 43 testes da sonda/adaptador/vault-check e 10 testes de documentação aprovados na verificação final.

Comando da amostra final:

```bash
python3 -B -m tools.p0_pumpswap.probe \
  --duration 60 --enrich-sample 0 --block-samples 5 \
  --rpc-rps 3 --finality-wait 35 \
  --events-gzip-out /tmp/opencode/p0a6/events.jsonl.gz \
  --max-events 100000 --omit-events \
  --out /tmp/opencode/p0a6/result.json
```

## Consumo real

| Recurso | Valor medido |
|---|---:|
| Tempo total do processo | 65,57 s |
| Janela de observação | 59,848 s |
| Mensagens WebSocket | 28.044 |
| Bytes WebSocket | 72.770.452 (≈72,8 MB) |
| Bytes HTTP | 12.326.789 (≈12,3 MB) |
| Tráfego total | ≈85,1 MB |
| Chamadas HTTP | 9 |
| Eventos gravados | 12.248 |
| Arquivo de eventos gzip | 3.689.948 B (≈3,69 MB) |
| Erros de conexão | 0 |

A tentativa anterior de 180 s foi encerrada pelo endpoint em 39,21 s com `ConnectionClosedError: sent 1002 (protocol error); no close frame received`. O endpoint público não é estável para coleta contínua.

## Eventos atribuídos ao PumpSwap

O coletor passou a considerar apenas `Program data` emitido enquanto o PumpSwap era o programa mais interno na pilha de logs. Isso corrigiu uma contaminação da amostra anterior: um “DepositEvent” de 105 bytes vinha de outro programa (`99vQw...`) e havia sido falsamente atribuído ao PumpSwap.

| Classe | Quantidade |
|---|---:|
| Buy | 6.208 |
| Sell | 5.729 |
| CreatePool | 2 |
| Withdraw | 1 |
| Outros eventos Pump reconhecidos, brutos | 308 |
| Total | 12.248 |

Outros eventos: `CloseUserVolumeAccumulatorEvent` 225, `InitUserVolumeAccumulatorEvent` 61, `SweepPoolFeeEvent` 9, `CollectCoinCreatorFeeEvent` 4, `BoostBuyAndBurnEvent` 3, `ClaimCashbackEvent` 3, `ExtendAccountEvent` 2, `InitBoostEvent` 1.

Entre 10.855 invocações Pump bem-sucedidas, **10.850 tiveram ao menos um evento (99,954%)**. A amostra viu 451 pools e 7.361 usuários nos eventos. Nenhum **DepositEvent do PumpSwap** completo apareceu; o layout Deposit continua testado apenas sinteticamente.

## Cobertura e ordem

Cinco slots internos foram comparados a `getBlock`:

| Slot | Canônicas | Observadas | Faltando | Extras | Inversões |
|---|---:|---:|---:|---:|---:|
| 479.092.193 | 46 | 46 | 0 | 0 | 20 |
| 479.092.263 | 49 | 49 | 0 | 0 | 43 |
| 479.092.333 | 40 | 40 | 0 | 0 | 10 |
| 479.092.402 | 69 | 69 | 0 | 0 | 14 |
| 479.092.472 | 43 | 43 | 0 | 0 | 19 |
| **Total** | **247** | **247** | **0** | **0** | **106** |

A cobertura de assinaturas é exata; a ordem de chegada no WebSocket não é a ordem canônica. O stream serve para dados por slot, não para afirmar ordem exata intrasslot.

## Adaptador offline

`tools/p0_pumpswap/adapter.py` foi executado sem rede sobre os 12.248 eventos:

| Resultado | Valor |
|---|---:|
| Buy/Sell decodificados | 11.937 |
| CreatePool decodificados | 2 |
| Withdraw decodificados | 1 |
| Pools com estado de reservas | 450 |
| Carteiras com fluxos | 5.967 |
| Eventos de transação com erro excluídos | 189 |
| Transições de reservas verificadas | 11.299 |
| Divergências | **2 (0,0177%)** |
| Erros de decodificação | 0 |

As reservas do evento são o estado **pré-trade**. A verificação usa o delta do evento anterior e ignora transações revertidas; depois das correções, a consistência foi 99,98%. As duas divergências restantes não foram investigadas e podem envolver ordem, eventos auxiliares ou saltos por amostragem.

## Validação contra vaults reais

Para 3 eventos Buy/Sell e 1 Withdraw de transações com um único evento, foram obtidos:

1. a conta atual da pool para descobrir as vaults;
2. a transação original;
3. `preTokenBalances` das vaults no instante da transação.

Resultado: **4 de 4 eventos** tiveram `pool_base_reserves` e `pool_quote_reserves` exatamente iguais aos saldos das vaults. As três amostras Buy/Sell e a amostra Withdraw passaram em base e quote. Isso valida a semântica pré-trade e a associação evento/pool no escopo amostrado.

## Armazenamento

O gzip de eventos cresceu a ≈5,33 GB/dia na taxa desta janela, excluindo sistema, índices, logs e backups. Em 200 GB da OCI, isso corresponderia a ≈37,5 dias teóricos, sem margem para o restante do sistema. A amostra de 60 s não prova taxa contínua nem compressão em 30 dias.

## Limitações

- Ordem intrasslot não confiável: 106 inversões e nenhum `tx_index` no WebSocket.
- Nenhum DepositEvent completo do PumpSwap na amostra; somente teste sintético.
- Eventos auxiliares de boost/taxas/volume não foram aplicados ao estado.
- O pool account foi lido no estado atual apenas para obter vaults; a comparação usa `preTokenBalances` históricos.
- Fluxos de carteiras são fluxos observados, não PnL nem saldo completo; a amostra começa no primeiro evento visto.
- A conexão pública caiu numa tentativa de janela maior; coleta contínua não foi validada.

## Gate

A Opção A está concluída no escopo de amostra: coleta curta, decodificação de Buy/Sell/Create/Withdraw, reconstrução de pools e validação contra vaults. Ela **não** aprova coleta contínua, shadow, capital ou gasto.

O harness B0/B1/B1b foi executado em seguida. Ver [Harness B0/B1/B1b](../../wiki/harness-b0-b1b-pumpswap.md), [resultado 0 bps](2026-12-08-p0a-harness-dryrun-0bps.json) e [100 bps](2026-12-08-p0a-harness-dryrun-100bps.json). B1b ficou positivo apenas antes de custos e negativo com 100 bps ilustrativos, em amostra de 30 s pós-aquecimento e forte concentração. Próximo passo: mais janelas temporais, sem alterar o harness na avaliação. Nenhuma decisão nova foi selada.
