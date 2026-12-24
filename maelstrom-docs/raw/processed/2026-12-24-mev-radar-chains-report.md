# Relatório: Radar *kill-fast* de chains EVM para arbitragem atômica e liquidações (D-037) — PASSAR (Etapa 1)

**Data:** 2026-12-24. **Plano:** [radar de chains EVM](../../plans/2026-12-24-mev-radar-chains-porta.md) ([D-037](../../DECISIONS.md)). **Script:** [`tools/mev/chain_radar.py`](../../../tools/mev/chain_radar.py) (6 testes unitários). **Evidências:** [`analysis.json`](2026-12-24-mev-radar-chains/analysis.json), [`requests.json`](2026-12-24-mev-radar-chains/requests.json), [`manifest.json`](2026-12-24-mev-radar-chains/manifest.json). Somente leitura pública, R$ 0, sem bot, sem capital; `v5b`, `v6` e `D-036` intocadas.

## Veredito pré-registrado da Etapa 1 (mapa): **PASSAR**

**5 chains EVM emergentes** cumpriram simultaneamente os 4 critérios pré-registrados (piso de `PASSAR`: `≥ 3`). Mesmo antes da correção de apelidos entre endpoints da própria DefiLlama, **3 chains** já haviam passado (`Ink`, `Monad`, `Arc`).

**Ressalva crítica:** `PASSAR` na Etapa 1 confirma apenas que **existe terreno estrutural** (fragmentação real entre múltiplas DEXs + mercados de empréstimo relevantes fora das 7 chains EVM saturadas). **Não comprova lucro livre de concorrência:** medir quantas oportunidades sobram sem bots capturarem exigiria uma Etapa 2 lendo blocos reais de 1–2 finalistas, mediante novo plano e aprovação explícita.

## Coleta
- **7 consultas HTTP gratuitas** desta máquina local (teto de 15; nenhum `429`):
  - DefiLlama `/v2/chains`, `/protocols`, `/overview/dexs`: todas HTTP 200 (`~12,8 MB` brutos compactados em `raw/*.json.gz`, fora do git, SHA-256 em `manifest.json`);
  - L2Beat `/api/scaling/summary`: HTTP **410 Gone** (endpoint antigo descontinuado; era apenas descritivo, sem efeito nos critérios);
  - DexScreener search (descritivo nas 3 primeiras aprovadas da rodada inicial): 3 consultas HTTP 200.
- **Universo varrido:** `426` chains na DefiLlama → `237` EVMs emergentes (`19` na faixa `US$ 20 mi–2 bi`), `8` entradas de EVMs saturadas (`Ethereum`, `Base`, `BSC`, `Arbitrum`, `Polygon`, `Avalanche`, `OP Mainnet`/`Optimism`) e `22` não-EVMs com TVL `≥ US$ 20 mi`.

## As 5 chains EVM emergentes aprovadas (Etapa 1)

| Chain | Chain ID | TVL | Volume DEX 24 h | DEXs ≥ US$ 500 k (total) | Fatia da maior DEX | Lending TVL | Principais DEXs e Lending |
|---|---:|---:|---:|---:|---:|---:|---|
| **Robinhood Chain** | `4663` | US$ 995,2 mi | **US$ 252,2 mi** | **14** (77) | **32,7%** (`Uniswap V3`) | **US$ 679,1 mi** | DEX: Uniswap V3 (82,5M), V4 (79,4M), Aero Slipstream (40,5M), Metric V1 (26,3M), Ramses CL V2 (8,2M) · Lend: Morpho Blue (673,6M) |
| **Ink** *(Kraken)* | `57073` | US$ 160,9 mi | **US$ 23,6 mi** | **4** (15) | **53,4%** (`Uniswap V4`) | **US$ 110,0 mi** | DEX: Uniswap V4 (12,6M), Aero Slipstream (8,2M), Calamari (1,3M), Uniswap V3 (0,64M) · Lend: Tydro (110,0M) |
| **X Layer** *(OKX)* | *nulo na API* | US$ 266,4 mi | **US$ 20,3 mi** | **5** (—) | **62,9%** (`Uniswap V3`) | **US$ 183,3 mi** | DEX: Uniswap V3 (12,8M), V4 (4,1M), GMGN (0,97M), V2 (0,78M), Kaliber (0,76M) · Lend: Aave V3 (94,2M), Morpho Blue (89,1M) |
| **Monad** | `143` | US$ 628,2 mi | **US$ 17,0 mi** | **4** (25) | **66,5%** (`Uniswap V4`) | **US$ 577,8 mi** | DEX: Uniswap V4 (11,3M), V3 (1,77M), **Kuru CLOB** (1,31M), **Hanji Protocol** (1,20M) · Lend: Aave V3 (226M), Euler V2 (126M), Curvance (117M), Morpho (106M) |
| **Arc** | `5042` | US$ 566,4 mi | **US$ 14,7 mi** | **3** (21) | **80,0%** (`Uniswap V3`) | **US$ 461,2 mi** | DEX: Uniswap V3 (11,8M), Aero Slipstream (1,68M), V4 (1,21M) · Lend: Morpho Blue (323M), Aave V4 (138M) |

### Destaques fora do corte (apenas descritivos, sem mudar a regra)
- **Hyperliquid L1 / HyperEVM** (excluída pelo teto `≤ US$ 2 bi` e por `Hyperliquid L1` misturar HyperCore + HyperEVM sem `chainId` na DefiLlama): TVL `US$ 2,31 bi`, volume DEX/Spot 24 h de **`US$ 307,6 mi`** em **16 venues ≥ US$ 500 k** (incluindo `Hyperliquid Spot`, `Unit`, `Project X`, `nest CL`) e **`US$ 1,91 bi`** em empréstimos (`Hyperliquid Earn` `1,54 bi`, `HyperLend` `242 mi`, `Morpho Blue` `121 mi`).
- **Elysium (`99901`):** TVL `US$ 16,2 mi` (< `20 mi`) e sem lending, mas `US$ 24,7 mi/24 h` bem fragmentados em `6` DEXs (`top 37,5%`).
- **Flare:** TVL `US$ 100,2 mi`, lending `US$ 55,1 mi`, `4` DEXs `≥ 500 k`, mas volume 24 h total de `US$ 4,0 mi` (< `5 mi`).
- **Plasma (`9745`):** TVL `US$ 341,3 mi`, lending `US$ 302,5 mi`, mas apenas `2` DEXs `≥ 500 k` (`US$ 2,7 mi/24 h`).

## Correção de junção de nomes (auditada 100% offline, sem mudar critérios)
Na primeira execução, a auditoria dos brutos revelou que a DefiLlama usa chaves diferentes entre `/v2/chains`, `/protocols` e `/overview/dexs` (ex.: `Robinhood Chain` vs. `robinhood`, `X Layer` vs. `xlayer`, `BSC` vs. `Binance`, `Avalanche` vs. `avax`, `OP Mainnet` vs. `optimism`), e omite `chainId` em algumas EVMs conhecidas (`X Layer`, `Flare`). O mapa de apelidos (`CHAIN_ALIASES` + `EVM_KNOWN_NULL_CHAIN_ID`) foi adicionado com teste unitário e reexecutado 100% offline (`--offline`, 0 consultas novas), sem alterar nenhum limiar pré-registrado. O veredito já era `PASSAR` antes da correção (`3 → 5` aprovadas).

## Leitura técnica
1. **O padrão de clones se confirma — mas há contratos próprios interessantes:** nas 5 finalistas dominam os mesmos moldes EVM (`Uniswap V3/V4`, `Aero Slipstream`, `Morpho Blue`, `Aave V3/V4`, `Euler V2`), o que valida a ideia de motor modular único. Em paralelo, **Monad** combina AMMs com livros/protocolos nativos (`Kuru CLOB`, `Hanji Protocol`, `Curvance`) e **Ink** tem lending próprio (`Tydro`, `US$ 110 mi`) — justamente onde adaptadores genéricos de bots prontos costumam demorar mais a chegar.
2. **Atenção ao viés de volume em *Robinhood Chain* e *Arc*:** `Robinhood Chain` (`US$ 252 mi/24 h`) já tem porte de L2 grande (acima de `Arbitrum` hoje em volume diário), o que sugere forte presença de bots profissionais; `Arc` ficou no limite exato da trava de monopólio (`79,97%` na Uniswap V3).
3. **O que ainda NÃO sabemos:** esta foto de 24 h (véspera de Natal) não mede competição real bloco a bloco, política do sequenciador (FCFS vs. leilão de prioridade), custo de gás nem lucro residual de arbitragem ou liquidações.

## Próximo passo eventual (aguarda decisão do fundador)
Nenhum bot ou Etapa 2 foi autorizado. Se o fundador quiser avançar depois da leitura de `D-036`, o passo lógico barato e só leitura seria uma **Etapa 2** escolhendo 1–2 finalistas (ex.: **Monad** e **Ink**, ou **X Layer**) para baixar uma janela curta de blocos públicos via RPC gratuito e medir: (a) quantas arbitragens/liquidações ocorreram, (b) quantos endereços de bots dominam o volume e (c) qual margem líquida sobrou acima do gás.
