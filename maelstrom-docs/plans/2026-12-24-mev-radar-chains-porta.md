# Porta de entrada: Radar *kill-fast* de chains EVM para arbitragem atômica e liquidações (D-037)

**Status:** aprovado pelo fundador em 2026-12-24 como exceção exploratória só leitura a [D-001](../DECISIONS.md) (sem alterar D-007/D-009, sem código de bot, sem capital e mantendo `v5b`, `v6` e `D-036` intocadas). Critérios congelados **antes** de qualquer consulta.

## Pergunta (Etapa 1 — mapa de terreno)
Existem hoje **L1s/L2s EVM emergentes** (fora das chains já dominadas por leilões MEV ultramaduros) com liquidez fragmentada entre múltiplas DEXs e mercados de empréstimo ativos o bastante para justificar medir blocos reais numa eventual Etapa 2?

**Limite explícito:** esta Etapa 1 mapeia apenas estrutura pública (TVL, número de DEXs, concentração de volume e empréstimos). Ela **não** mede quanto lucro de arbitragem ou liquidação ficou sem ser capturado por bots concorrentes — isso exigiria uma Etapa 2 lendo blocos on-chain das finalistas, com nova aprovação.

## Fontes públicas gratuitas (≤ 15 consultas, R$ 0, desta máquina local)
1. **DefiLlama** (`api.llama.fi`):
   - `GET /v2/chains` — TVL por chain;
   - `GET /protocols` — protocolos por chain, categoria (`Lending`, `Dexs`) e linhagem (`forkedFrom`);
   - `GET /overview/dexs?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true` — volume 24 h e 7 d por DEX e por chain.
2. **L2Beat** (`l2beat.com/api/scaling/summary` — descritivo, tolera mudança de endpoint sem invalidar o critério): marca quais candidatas são L2s/rollups e sua classificação.
3. **DexScreener** (`api.dexscreener.com` — opcional/descritivo, ≤ 5 chamadas só nas top candidatas): confere pares ativos e liquidez visível por DEX.

Ritmo: sequencial, pausa ≥ 1 s entre consultas; para imediatamente em HTTP 429 ou erro repetido.

## Critérios pré-registrados (fixados antes dos dados)

### Exclusões *a priori*
- **Não-EVM** (ex.: Solana, Sui, Tron, Aptos, TON, Bitcoin, Starknet, Osmosis, Near, Algorand, Cardano, Ripple, Stellar, Polkadot, Cosmos, Stacks, Move/SVM puras) — fora do escopo do motor EVM modular único. Chains com ambiente EVM explícito (ex.: HyperEVM, Berachain, Monad, Sonic, Unichain, Katana, Plasma, Scroll, Linea, Mantle, Mode, Sei, Taiko, Gnosis, Fraxtal, World Chain, Ink, Soneium, Abstract, Flare, Rootstock, etc.) entram.
- **Chains EVM já saturadas por leilões MEV maduros** (exibidas em tabela separada de referência, não como candidatas): `Ethereum`, `Arbitrum`, `Base`, `Optimism`, `BSC`, `Polygon`, `Avalanche`.

### Zona doce de candidata (os 4 critérios ao mesmo tempo)
1. **TVL na chain:** entre **US$ 20 milhões** e **US$ 2 bilhões**.
2. **Fragmentação de DEXs:** pelo menos **3 DEXs distintas** na chain com volume de 24 h **≥ US$ 500 mil** cada, e volume DEX de 24 h somado da chain **≥ US$ 5 milhões**.
3. **Mercado de empréstimo (liquidações):** pelo menos **1 protocolo de `Lending`** na chain com TVL **≥ US$ 5 milhões**.
4. **Sem monopólio de uma única DEX:** a maior DEX da chain responde por **≤ 80%** do volume DEX de 24 h da chain (fragmentação real entre pools).

### Veredito da Etapa 1
- **PASSAR:** **≥ 3** chains EVM emergentes cumprem os 4 critérios (justifica propor plano de Etapa 2 para medir oportunidades reais em blocos de 1–2 finalistas, com nova aprovação).
- **INCONCLUSIVO:** **1 ou 2** chains cumprem os 4 critérios.
- **PARAR:** **0** chains cumprem os 4 critérios.

## Entregáveis
- Script testado (`tools/mev/chain_radar.py` + `tools/mev/test_chain_radar.py`).
- Evidências em `maelstrom-docs/raw/processed/2026-12-24-mev-radar-chains/` (`analysis.json`, `requests.json`, `manifest.json`; brutos pesados no `.gitignore` ou compactados conforme tamanho).
- Relatório em `maelstrom-docs/raw/processed/2026-12-24-mev-radar-chains-report.md`.
