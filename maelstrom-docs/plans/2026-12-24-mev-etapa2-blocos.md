# Etapa 2 (D-038): Leitura forense de blocos públicos em Ink e Monad (MEV, competição e gás)

**Status:** autorizado pelo fundador em 2026-12-24 (“roda a etapa 2”), em continuidade ao `PASSAR` da Etapa 1 ([D-037](../DECISIONS.md), [relatório](../raw/processed/2026-12-24-mev-radar-chains-report.md)). Somente leitura de RPCs públicos gratuitos desta máquina local, R$ 0, sem bot, sem carteira, sem ordens, sem capital; `v5b`, `v6` e `D-036` intocadas.

## Pergunta
Nas duas finalistas tecnicamente mais interessantes da Etapa 1 (**Ink** e **Monad**; **X Layer** como reserva somente se um dos dois RPCs bloquear), existe fluxo real de arbitragem atômica e liquidações com **espaço competitivo respirável** para um dev solo — ou a competição já está saturada por poucos bots em guerra de gás/latência?

## Alvos e fontes públicas gratuitas (≤ 200 consultas RPC por chain, R$ 0)
1. **Ink Mainnet** (`chainId 57073`): `https://rpc-gel.inkonchain.com`
2. **Monad Mainnet** (`chainId 143`): `https://rpc.monad.xyz`
3. **Reserva** (só se um dos dois acima recusar `eth_getLogs` ou bloquear): **X Layer** (`chainId 196`, `https://rpc.xlayer.tech`).

Ritmo: sequencial, pausa ≥ 0,35 s entre chamadas, parada imediata em HTTP 429 ou erro repetido.

## Desenho da medição (fixado antes de qualquer chamada RPC)

### Eventos canônicos monitorados (`eth_getLogs`)
- **Swaps:** Uniswap V2/Solidly (`0xd78ad95f…`), Uniswap V3/Aero Slipstream/Algebra (`0xc42079f9…`), Uniswap V4 (`0x40e9cecb…`).
- **Liquidações:** Aave V3/Tydro `LiquidationCall` (`0xe413a321…`), Morpho Blue `Liquidate` (`0xa4946ede…`), Compound V2 `LiquidateBorrow` (`0x298637f6…`).
- **Transferências ERC-20 (`Transfer`, `0xddf252ad…`):** lidas nos recibos das transações multi-pool para separar **arbitragem atômica cíclica real** de swaps roteados de usuário.

### Janela por chain
1. **Piloto adaptativo (≤ 6 chamadas):** lê `eth_chainId`, `eth_blockNumber`, dois blocos espaçados (para medir `block_time_s`) e testa o tamanho máximo de lote aceito por `eth_getLogs` (`500` → `200` → `100` → `50` → `10` blocos).
2. **Janela de Swaps / Arbitragem:** até **`2.000` blocos contínuos** mais recentes (ou o máximo que couber em `≤ 40` lotes `eth_getLogs`, mínimo `500` blocos para validade).
3. **Recibos de transações multi-pool (`≥ 2` swaps em `≥ 2` pools distintos na mesma tx):** busca `eth_getTransactionReceipt` de até **`60` txs** multi-pool (amostra determinística se > 60) mais até **`30` txs de swap simples** (1 pool) como controle de `effectiveGasPrice` e `transactionIndex`.
4. **Janela de Liquidações:** até **`20.000` blocos** mais recentes (em até `≤ 25` lotes `eth_getLogs`, respeitando o teto de lote da chain).

### Classificação determinística de Arbitragem Cíclica Atômica
Para cada recibo de transação multi-pool (com `status == 1`):
- Calcula o fluxo líquido (`recebido − enviado`) por token ERC-20 para o conjunto `{tx.from, tx.to}` (ignorando transferências internas entre `tx.from` e `tx.to`).
- Classifica como **`cyclic_arb`** se:
  - há **≥ 1 token com fluxo líquido estritamente positivo (`> 0`)**;
  - **nenhum** token tem fluxo líquido negativo (`< 0`);
  - e a transação executou swaps em **≥ 2 pools distintos** (endereço de pool distinto, ou `poolId` distinto em Uniswap V4).
- Caso contrário, classifica como **`user_routed_swap`** (ex.: agregador comprando token B com token A) ou **`other_multi`** (sem transfer líquido atribuído a `from/to`, ex.: lucro enviado a cofre terceiro — reportado à parte como diagnóstico!).

### Métricas reportadas por chain
- Frequência de `cyclic_arb` por hora e fração de txs multi-pool que são `cyclic_arb`.
- **Competição:** bots distintos (`tx.from` / `tx.to`), fatia do **Top 1** e **Top 3**, e HHI.
- **Guerra de gás (PGA):** razão `mediana effectiveGasPrice(arbs) / mediana effectiveGasPrice(swaps simples)` e `p90`.
- **Corrida de topo de bloco:** fração de `cyclic_arb` com `transactionIndex ≤ 1` (e mediana de `transactionIndex`).
- **Sinal de persistência entre blocos (descritivo):** após swaps grandes em pools V3/V4 (`|Δtick| ≥ 20`, ~20 bps), distribuição do atraso em blocos (`Δblock = 0` vs. `≥ 1`) até o próximo swap em direção oposta no mesmo pool.
- **Liquidações:** contagem total e liquidadores únicos na janela longa.

## Critérios pré-registrados (por chain)
- **PASSAR** (justifica estudar arquitetura de adaptador/simulador local em plano futuro):
  1. Amostra válida (`≥ 500` blocos contínuos);
  2. Fluxo real de arbs: **`≥ 10` arbs cíclicas confirmadas** (ou **`≥ 15 arbs/hora`**);
  3. Competição respirável: **Top 1 bot `≤ 70%`** das arbs **E** razão mediana de gás `arbs / swaps simples` **`≤ 3,0×`**;
  4. Sem domínio exclusivo de topo de bloco: fração de arbs em `transactionIndex ≤ 1` **`≤ 70%`** (ou mediana de atraso pós-choque `≥ 1` bloco).
- **PARAR:** amostra válida e (fluxo `< 3 arbs/hora` com `0` liquidações **OU** guerra de gás `> 5,0×` **OU** `Top 1 > 80%` somado a `> 80%` em `transactionIndex ≤ 1`).
- **INCONCLUSIVO:** demais casos (inclusive amostra `< 500` blocos por limite de RPC ou lucro enviado a terceiros impedindo classificação limpa).

## Entregáveis
- `tools/mev/block_probe.py` e `tools/mev/test_block_probe.py`.
- `maelstrom-docs/raw/processed/2026-12-24-mev-etapa2-blocos/` (`analysis.json`, `requests.json`, `manifest.json`).
- `maelstrom-docs/raw/processed/2026-12-24-mev-etapa2-blocos-report.md`.
