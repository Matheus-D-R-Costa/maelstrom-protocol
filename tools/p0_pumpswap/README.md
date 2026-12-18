# P0 — Sonda PumpSwap

Sonda descartável e **somente leitura** para medir se endpoints gratuitos entregam assinaturas e metadados do PumpSwap.

`pump_amm_events.json` contém apenas os 27 nomes e discriminadores de eventos do IDL público do PumpSwap, usado para distinguir eventos Pump de dados de outros programas.

Não assina, não envia transações e não usa chave privada.

## Execução

```bash
python3 -B -m tools.p0_pumpswap.probe \
  --duration 60 \
  --enrich-sample 20 \
  --block-samples 3 \
  --rpc-rps 5 \
  --out /tmp/opencode/p0-pumpswap.json
```

## Amostra limitada

```bash
python3 -B -m tools.p0_pumpswap.probe \
  --duration 60 --enrich-sample 10 --block-samples 5 --rpc-rps 3 \
  --events-gzip-out /tmp/p0a-events.jsonl.gz --max-events 100000 \
  --omit-events --out /tmp/p0a-result.json
```

O arquivo gzip contém Buy/Sell decodificados e os demais eventos Pump em bruto. O stream bruto não é salvo.

## Adaptador offline

```bash
python3 -B -m tools.p0_pumpswap.adapter \
  --events /caminho/events.jsonl.gz --out /tmp/adapter-summary.json
```

Não usa rede. Decodifica Buy/Sell/CreatePool/Withdraw e reconstrói pools/carteiras a partir da amostra.

## Verificação de vaults

```bash
python3 -B -m tools.p0_pumpswap.vault_check \
  --events /caminho/events.jsonl.gz --limit 3 --types buy,sell \
  --out /tmp/vault-check.json
```

Faz somente leitura RPC: uma consulta da pool e uma transação por evento.

## Harness B0/B1/B1b

```bash
python3 -B -m tools.p0_pumpswap.harness \
  --events /caminho/events.jsonl.gz --warmup-seconds 30 \
  --horizon-seconds 10 --fee-bps 0 --out /tmp/harness.json
```

Não usa rede. É um dry-run de engenharia, não uma estimativa de rentabilidade.

## Testes

```bash
python3 -B -m unittest tools.p0_pumpswap.test_probe tools.p0_pumpswap.test_adapter tools.p0_pumpswap.test_vault_check tools.p0_pumpswap.test_harness -v
```

## Limites

- A janela curta não demonstra cobertura 24/7.
- O RPC público não representa todos os limites dos planos gratuitos.
- `logsSubscribe` entrega assinatura/logs; `getTransaction` complementa metadados.
- O resultado não demonstra rentabilidade nem valida um adaptador de pool.
