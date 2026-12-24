# Relatório: Etapa 2 (D-038) — Sonda forense de blocos em Ink, Monad e X Layer

**Data:** 2026-12-24. **Plano:** [Etapa 2 blocos EVM](../../plans/2026-12-24-mev-etapa2-blocos.md) ([D-038](../../DECISIONS.md)). **Script:** [`tools/mev/block_probe.py`](../../../tools/mev/block_probe.py) (`7` testes específicos; `13/13` verdes em `tools/mev`). **Evidências:** [`analysis.json`](2026-12-24-mev-etapa2-blocos/analysis.json), [`requests.json`](2026-12-24-mev-etapa2-blocos/requests.json), [`manifest.json`](2026-12-24-mev-etapa2-blocos/manifest.json). Somente leitura de RPCs públicos gratuitos desta máquina local, R$ 0, sem bot nem capital; `v5b`, `v6` e `D-036` intocadas.

## Síntese executiva (critério estrutural × realidade econômica)

| Chain | Blocos swaps (janela) | Arbs cíclicas ERC-20 (amostra / est. h) | Bots únicos (Top 1) | Razão de gás (med.) | Topo do bloco (`idx ≤ 1`) | Liquidações (`2.500` bl.) | Veredito formal (estrutura) | **Auditoria de lucro real em US$** |
|---|---:|---:|---:|---:|---:|---:|---|---|
| **Ink** (`57073`) | 2.000 (`33 min`) | **0** / 60 (`0,0/h`) | 0 | — | — | 0 | **PARAR** | Sem arbs ERC-20 fechadas na amostra (`5` swaps V4 nativos não verificáveis sem `tx.value`). |
| **Monad** (`143`) | 2.000 (`10 min`) | **5** / 60 (`52,6/h`) + `16` tesouraria | 2 (`60%`) | `1,16×` | `0%` | 0 | **PASSAR** *(estrutural)* | **Centavos:** maior arb líquida = **`+0,564 MON ≈ US$ 0,0048`** (meio centavo; bot pagou `560 gwei` = `4,7×` gás normal); as `16` de tesouraria renderam `US$ 0,000001–0,000080`. |
| **X Layer** (`196`, reserva) | 2.000 (`33 min`) | **2** / 60 (`16,4/h`) + `1` tesouraria | 2 (`50%`) | `1,27×` | `50%` | 0 | **PASSAR** *(marginal)* | **Centavos:** as 3 arbs somaram **`US$ 0,00004`**, **`US$ 0,0004`** e **`US$ 0,062`** (6 centavos). |

**Leitura honesta (o achado que realmente decide):** embora **Monad** e **X Layer** tenham passado formalmente na régua mecânica de estrutura (há arbs ocorrendo, poucos bots e sem guerra generalizada de gás na mediana), **a auditoria forense dos recibos reais mostrou que o tamanho econômico das arbitragens atômicas em dia normal já foi espremido para frações de centavo (`US$ 0,00004` a `US$ 0,06` por transação)**.
- Na **Monad** (`MON ≈ US$ 0,0085` em dez/2026), mesmo somando 100% do lucro líquido das arbs `WMON` medidas (`~US$ 0,001` na mediana × `~53 arbs/h`), o bolo inteiro da chain em ritmo normal é da ordem de **`~US$ 1–2/dia` (~`US$ 30–60/mês`)**, já disputado por bots existentes (com o maior lucro de meio centavo já gerando lance de gás de `560 gwei`).
- **Conclusão prática recomendada ao fundador:** **não construir bot de arbitragem atômica simples para Ink, Monad ou X Layer** — o retorno em dias normais não cobre custo de infraestrutura nem tempo de engenharia.

## Coleta e correções de auditoria (100% transparentes)
- **Consultas RPC:** `146` chamadas em **Monad** e `146` em **X Layer** (acionada como reserva automática), mais a coleta completa de **Ink** (todos os 4 arquivos `.json.gz` salvos antes de uma exceção local no resumo), todas sem HTTP `429`. O limite de `eth_getLogs` medido foi de `100` blocos por chamada nas três chains (o que limitou a janela longa de liquidações a `2.500` blocos em `25` chamadas).
- **Três bugs do classificador encontrados e corrigidos 100% offline (com testes unitários novos, 0 chamadas RPC extras):**
  1. **ERC-721 `Transfer` com `data: "0x"` (Ink):** transferências de NFTs de liquidez (4 tópicos, `data == "0x"`) quebravam `_hex_int`. Corrigido exigindo `len(topics) == 3` (ERC-20) e `_hex_int("0x") == 0`.
  2. **Dupla contagem de `Withdrawal` (Monad/Ink):** bots que recebiam `WMON`/`WETH` via `Transfer` e depois chamavam `withdraw()` tinham o valor somado duas vezes; corrigido porque `Withdrawal` apenas converte o token já recebido em moeda nativa (fluxo líquido zero).
  3. **Falso positivo de entrada nativa na Uniswap V4:** na Uniswap V4, swaps pagos com `MON`/`ETH` nativo via `msg.value` não emitem `WETH.Deposit`, fazendo compras comuns ou ciclos parciais parecerem `+114` a `+448 WMON` de lucro. A classificação estrita passou a exigir **ciclo ERC-20 fechado** (`outflow > 0` e `inflow > outflow` do mesmo token) e separou entradas nativas V4 em `native_v4_unverified` (`12` txs em Monad, `5` em Ink, `1` em X Layer).

## Detalhe dos lucros reais auditados nos recibos

### Monad (`latest_block = 133.688.219`, `block_time = 0,305 s`, `1 MON ≈ US$ 0,0085`)
- **5 arbs `WMON` (`0x3bd359c1…`) fechadas no par `{from, to}`:**
  1. `0x0d0df22ae6` (`bot 0xbb6044e4`, `idx 14`, `560,8 gwei`): `+0,7843 WMON` bruto − `0,2205 MON` gás = **`+0,5638 MON` (`+US$ 0,0048`)**
  2. `0x993d58894f` (`bot 0x4c1efb24`, `idx 4`, `138,6 gwei`): `+0,1367 WMON` − `0,0750 MON` gás = **`+0,0617 MON` (`+US$ 0,0005`)**
  3. `0x1cc323313f` (`bot 0x4c1efb24`, `idx 19`, `160,0 gwei`): `+0,0700 WMON` − `0,0422 MON` gás = **`+0,0278 MON` (`+US$ 0,0002`)**
  4. `0xdebb611343` (`bot 0xbb6044e4`, `idx 14`, `103,0 gwei`): `+0,0306 WMON` − `0,0270 MON` gás = **`+0,0036 MON` (`+US$ 0,00003`)**
  5. `0x1ac3458545` (`bot 0xbb6044e4`, `idx 20`, `103,0 gwei`): `+0,0010 WMON` − `0,0440 MON` gás = **`−0,0430 MON` (prejuízo líquido)**
- **16 ciclos de tesouraria terceira (`bot 0xdb9b1e94` → `0xe4b97db5` em `USDC` 6 casas):** lucros de `1` a `80` unidades (`US$ 0,000001` a `US$ 0,000080`), pagando `~0,08 MON ≈ US$ 0,00068` de gás por tx.
- **Reversões pós-choque (`≥ 20` ticks em V3/V4):** `11` choques, `5` revertidos com mediana de `20` blocos (`~6 s`), `0%` no mesmo bloco.

### Ink (`block_time = 1,0 s`, `7.540` swaps, `1.343` txs multi-pool)
- **`0` arbs cíclicas ERC-20 confirmadas** nos `60` recibos amostrados (`44` `other_multi`, `11` `user_routed_swap`, `5` `native_v4_unverified`).
- **`2.450` choques `≥ 20` ticks** (`2.141` revertidos, mediana `16` blocos, `12,8%` no mesmo bloco) — indicando movimento frequente em pools rasos/memecoins, mas sem evidência de arbitragem atômica lucrativa capturada em ERC-20 na amostra.

### X Layer (`latest_block = 79.376.870`, `block_time = 1,0 s`)
- **2 arbs `actor` + `1` tesouraria em `60` recibos:** `+US$ 0,000041` (`USDT0`), `+US$ 0,000408` (`USDC`) e `+US$ 0,0622` (tesouraria).
- **`90` choques `≥ 20` ticks:** `89` revertidos, `33,7%` no mesmo bloco, mediana de `1` bloco (arbitragem rápida já presente).

## Limites honestos desta sonda
1. **Janela curta em véspera de Natal (`24/12`, `10–33 min` de swaps e `13–42 min` de liquidações):** não captura **dias de crash violento** (`-15%` numa hora), quando surgem as grandes **liquidações** (Aave/Morpho/Euler/Tydro) e arbitragens gordas. O resultado prova que o *carrego diário normal* é de centavos, não descarta picos raros em dias de pânico.
2. **Swaps com `MON`/`ETH` nativo na Uniswap V4 (`12` em Monad, `5` em Ink):** sem consultar `eth_getTransactionByHash` (`tx.value`), o lucro líquido exato dessas txs não foi isolado.
3. **CLOBs nativos (`Kuru`, `Hanji`) e protocolos não-canônicos:** eventos fora dos 3 tópicos padrão de AMM e 3 tópicos padrão de lending não aparecem nesta varredura.

## Próximo passo sugerido (decisão do fundador)
Encerrar a rota de **arbitragem atômica simples em DEXs de Ink/Monad/X Layer** como economicamente pequena demais em regime normal (centavos por operação). Manter o foco no resultado de `D-036` (Polymarket MM) e nas leituras de 19–21/01 de `v5b` e `v6` na OCI.
