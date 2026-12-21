# Forward shadow — Etapa 1 v5b (varredura integral `perpAllTime` + controle pareado)

## Resultado e revisão

Lista **v5b congelada em 2026-12-20T23:45:02Z**: **Principal = 10** e **Controle = 10**, estritamente disjuntos e **100% pareados 1-para-1 em `accountValue` na banda `[0,5×, 2,0×]`** (razões observadas entre `0,64×` e `1,98×`; mediana Principal **US$ 196,9 mil** × Controle **US$ 157,2 mil**).

- **Motivação (autorização explícita do fundador):** a execução inicial [v5](2026-12-20-hyperliquid-shadow-select-report-v5.md) parou honestamente com 5 aprovados (< mínimo de 6) porque `MAX_PORTFOLIO_CANDIDATES = 400` examinava apenas os primeiros 20,3% de `stage1_perf`. Na **v5b**, **nenhum filtro de qualidade, consistência ou copiabilidade foi relaxado**: apenas o alcance `MAX_PORTFOLIO_CANDIDATES` subiu de `400` para `2.000` (e `SELECT_MAX_INFO_CALLS` de `2.000` para `4.000`), cobrindo **100% das `1.970` contas elegíveis** do `stage1_perf` e eliminando qualquer truncamento residual por `allTime` PnL.
- **Congelado:** [2026-12-20-hyperliquid-shadow-watchlist-v5b.json](../../plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json), SHA-256 `847387df72d1cfac0054d84fb5ccccfd356c5308730a63495a63ba4a2e4c3d61` (verificado contra o corpo canônico).
- **Evidências:** [candidates.json](2026-12-20-hyperliquid-shadow-select-v5b/candidates.json), `fills-30d.json.gz` (local, ignorado por `*.gz`) e [requests.json](2026-12-20-hyperliquid-shadow-select-v5b/requests.json) (**`2.455` chamadas, `0` erros HTTP 429, `rate_limited: false`**). Artefatos de v1–v4 e da tentativa v5 permanecem intactos.

---

## Funil completo

| Etapa | Contas | Observação |
|---|---:|---|
| Leaderboard público | 48.437 | `stats-data.hyperliquid.xyz/Mainnet/leaderboard` |
| `stage1_size_active` (US$ 25 mil–5 mi, vol 30d ≥ US$ 25 mil, giro 0,5–30×) | 4.875 | Universo base idêntico para Principal e Controle |
| `stage1_perf_eligible` (`allTime` PnL ≥ US$ 50 mil) | 1.970 | Triagem leve inicial antes de separar spot de perps |
| Etapa 2 — Avaliados em `portfolio` (`perpAllTime` puro) | **1.970** (100%) | Zero truncamento por `allTime` PnL |
| Etapa 2 — Aprovados em consistência mensal de perps | **93** (4,72%) | ≥ 12 meses completos, ≥ 60% meses `+`, mediana > 0, PnL 12m > 0, melhor mês ≤ 50% |
| Etapa 3 — Avaliados em copiabilidade (ordem `consistency_score` desc) | **82** | Parou ao fechar os 10 melhores aprovados |
| Etapa 3 — **Principal aprovado** | **10** (12,2% dos 82) | Todos com `≤ 3` pos. abertas, `≥ 5` ciclos 30d, sem L/S atual e overlap L/S ≤ 10% |
| Etapa 4 — Controle avaliado / **aprovado pareado** | 126 → **10** (7,9%) | 1-para-1 em `[0,5×, 2,0×]` do `accountValue`, seed `20261220` |

### Motivos de reprovação (acumulam)
- **Etapa 2 — `perpAllTime` (1.877 reprovados entre 1.970):** `months < 12`: **1.244**; `positive_fraction < 60%`: **1.190**; `best_month_share > 50%`: **990**; `median_return <= 0`: **847**; `lookback_pnl <= 0`: **788**.
- **Etapa 3 — Copiabilidade Principal (72 reprovados entre 82):** `swing`: **55**; `hedge_overlap > 10%`: **28**; `positions > 3`: **26**; `long_short_now`: **24**; `hft`: **17**; `jumps`: **14**; `no_native_fills`: **9**; `hedger`: **1**; `martingale`: **0**.
- **Etapa 4 — Copiabilidade Controle (116 reprovados entre 126):** `swing`: **106**; `no_native_fills`: **40**; `hft`: **20**; `jumps`: **16**; `hedge_overlap`: **16**; `positions`: **12**; `long_short_now`: **7**; `hedger`: **3**; `martingale`: **2**.

---

## Watchlist Principal v5b (10)

Ordenada por `consistency_score = median_month_ret / max(stdev_month_ret, 0.005)` exclusivamente em `perpAllTime`:

| # | Endereço | Na v4? | `accountValue` US$ | `perpAllTime` PnL US$ | `perpMonth` PnL US$ | Score | Meses | % Meses `+` | Mediana/mês | Desvio/mês | Melhor mês / 12m | Hold med. | Ciclos 30d | Fills/dia | Overlap L/S | Pos. agora | Ativos 30d |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | `0xbcda96074512b8d5a75195b525a0d85c9b94b8d6` | Novo | 47.044 | +83.234 | −10.845 | **0,663** | 13 | 61,5% | +33,63% | 50,7% | 45,6% | 7,9 h | 21 | 20,4 | 0,0% | `HYPE` | HYPE |
| 2 | `0x3ea004bbb1004936e526bf97cbd796f0c78273d7` | Novo | 123.612 | +54.041 | +10.202 | **0,409** | 13 | 69,2% | +2,54% | **6,2%** | 30,4% | 3,0 h | 58 | 53,5 | 0,0% | `kPEPE` | kPEPE |
| 3 | `0x3f94463f2921e15350550c5664028711d40d5846` | Novo | 498.197 | +187.823 | −85.254 | **0,288** | 15 | 80,0% | +11,04% | 38,3% | 35,0% | 10,1 h | 9 | 6,4 | 0,0% | nenhuma | BTC, ETH, SOL |
| 4 | `0x92ec1dd166d6271a4f2780e8223d00f4ba3d3f44` | Novo | 81.031 | +69.235 | +1.887 | **0,288** | 22 | 68,2% | +3,56% | **12,4%** | 31,0% | 6,5 h | 8 | 5,0 | 0,0% | nenhuma | BTC, LIT, ZEC |
| 5 | `0x2a21cc5d8bcaa0d10078c99606b03ee46c58817d` | **v4 (#5)** | 244.770 | +133.462 | −12.281 | **0,262** | 14 | 78,6% | +12,12% | 46,3% | 46,2% | 4,2 h | 9 | 31,5 | 0,0% | `HYPE` | HYPE |
| 6 | `0x36e6dab460411e402aed071915a21f5c2ff9f223` | Novo | 176.145 | +121.441 | +32.495 | **0,216** | 12 | 66,7% | +15,74% | 72,9% | 45,7% | 5,7 h | 7 | 7,2 | 0,0% | `BTC` | BTC, ZEC |
| 7 | `0xcdf73290cb271fc6b5aa3723eae9a0086baaa50f` | Novo | 217.626 | +209.196 | +49.905 | **0,192** | 16 | 68,8% | +25,45% | 132,3% | 46,1% | 9,3 h | 12 | 15,9 | 0,0% | nenhuma | BTC, ETH, HYPE, SOL, ZEC |
| 8 | `0x3e6805e8694bb2b717a828c1bfa32df5d6580cc9` | Novo | 782.814 | +1.236.484 | −22.942 | **0,172** | 30 | 63,3% | +3,58% | 20,8% | 29,1% | 247,3 h | 7 | 24,6 | 0,0% | nenhuma | BTC, INJ, JUP, PYTH, UNI, VVV, WLFI |
| 9 | `0xfeca598e3909b1c5574b4d77828d40a75cc57fd4` | Novo | 139.579 | +72.406 | +15.035 | **0,123** | 15 | 60,0% | +1,93% | 15,6% | 39,8% | 9,3 h | 22 | 27,5 | 3,9% | `VVV, INIT` | 11 ativos (BTC, ETH, HYPE, SOL…) |
| 10 | `0x5db22b067c3ec6a8435ec37555abeab44cd58a21` | **v4 (#9)** | 1.004.459 | +1.489.078 | +585.513 | **0,112** | 15 | 66,7% | +9,03% | 80,7% | 40,8% | 233,8 h | 6 | 32,5 | 0,0% | `HYPE` | BTC, HYPE, JUP, PYTH, UNI, WLFI |

---

## Grupo Controle v5b (10 — pareado 1-para-1 em `[0,5×, 2,0×]`, seed `20261220`)

| # | Endereço | Pareado com | Razão `AV` | `accountValue` US$ | `allTime` PnL US$ | `month` PnL US$ | Hold med. | Ciclos 30d | Fills/dia | Overlap L/S | Pos. agora | Ativos 30d |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | `0xd262ce155d8730b5948b3add1141ccea6fcf1a84` | `0xbcda96…` | 1,20× | 56.390 | +30.214 | +2.433 | 12,9 h | 8 | 5,1 | 0,0% | `BTC` | BTC, SOL |
| 2 | `0x1ae749647101e2c80bc1426e687f04f6c3397afd` | `0x3ea004…` | 1,15× | 142.062 | −181.298 | −82.572 | 7,2 h | 6 | 11,2 | 0,0% | nenhuma | BTC, GRAM, HYPE |
| 3 | `0xb7658d7c63b6c1fc7254fe9402a95d044db70dbc` | `0x3f9446…` | 1,98× | 987.376 | +749.845 | +156.876 | 29,3 h | 6 | 46,6 | 0,0% | `VVV` | ENA, VVV, ZEC |
| 4 | `0x290278b944ccc81b4e39f2cd526b6cb4099e0f77` | `0x92ec1d…` | 1,43× | 115.699 | +42.082 | +2.236 | 52,6 h | 20 | 6,0 | 6,7% | nenhuma | 13 ativos (ARB, BTC, HYPE…) |
| 5 | `0xe030fec019fe9cbab01eab3106eb9ce32851e64d` | `0x2a21cc…` | 1,33× | 325.805 | +428.753 | −10.403 | 19,1 h | 5 | 6,4 | 3,7% | `WLD, ZRO, ZEC` | BTC, MON, SOL, WLD, ZEC, ZRO |
| 6 | `0x92e9b91aa2171694d740e7066f787739ca1af9de` | `0x36e6da…` | 0,98× | 172.274 | +263.984 | −5.502 | 6,9 h | 7 | 17,8 | 1,7% | nenhuma | BTC, ETH, HYPE, SOL, ZEC |
| 7 | `0x54eef5fa7131c68462e2b25f82f0be735321b3b8` | `0xcdf732…` | 0,64× | 140.271 | −28.933 | −7.367 | 22,0 h | 6 | 3,1 | 0,0% | `PONS` | BTC, MEME, PONS, SOL, UNI, ZEC |
| 8 | `0x2fd0115e3ac2082965992e2170e903c8cf4f003a` | `0x3e6805…` | 0,89× | 700.424 | +66.025 | +36.318 | 46,7 h | 9 | 15,5 | 0,0% | `ETH` | BTC, ENA, ETH, ZEC |
| 9 | `0xaf907c243f35fe015a5c2ede838ffffedd7fac21` | `0xfeca59…` | 0,72× | 100.464 | −3.298 | −512 | 3,6 h | 7 | 2,1 | 0,0% | `MET` | BTC, MET, STRK, ZEC |
| 10 | `0x885989fd94d30c150e6eaf897090509bce4f6aa8` | `0x5db22b…` | 1,68× | 1.687.120 | +3.270.531 | +236.271 | 27,2 h | 7 | 49,8 | 0,0% | nenhuma | BTC, HYPE, ZEC |

---

## Comparação estrutural: v4 × v5b

| Dimensão | v4 (em execução na OCI) | v5b (congelada) |
|---|---|---|
| Eixo de seleção | `allTime` PnL bruto (spot + perps) + `month_pnl > 0` | `consistency_score` exclusivo em **`perpAllTime`** (sem exigir `month_pnl > 0`) |
| Mediana `accountValue` Principal × Controle | US$ 1,33 mi × US$ 94 mil (**14,1×**) | US$ 196,9 mil × US$ 157,2 mil (**1,25×**, pareado 1-para-1) |
| Sobreposição com a v4 | — | **2/10** no Principal (`0x2a21cc…` e `0x5db22b…`); **0/10** no Controle |
| Concentração em `HYPE` no Principal | **9/10 (90%)** | **5/10 (50%)** (`BTC` 7/10, `ZEC` 4/10, `ETH` 3/10, `SOL` 3/10) |
| Correlação mensal média par-a-par (Principal) | Alta (10/10 `+` em ago/26; 7/10 `−` em out/26) | **`+0,096`** (~9,6%, quase descorrelacionados) |
| Overlap histórico long/short (Principal) | Não filtrado (`#8` reprovado na v5) | **9/10 com `0,0%`** e 1/10 com `3,9%` (teto ≤ 10%) |
| Ciclos fechados somados em 30d (Principal) | **61** (média 6,1/trader) | **159** (média 15,9/trader → ~2,6× mais eventos esperados) |
| Livros simulados no `forward_shadow.py` | 8 (`1x/2x × 3s/5s`, stop −10%) | **12** (`1x_stop`, `1x_mirror` sem stop fixo, `2x_stop` × `3s/5s` + guarda `clearinghouseState` + *netting*) |

---

## Orçamento de requisições no mesmo IP (v4 + v5b na OCI)

- **v4 (`~/maelstrom`, `maelstrom-shadow.service`, `--interval 30`):** ~`804` peso/min (~67% de `1.200/min`).
- **v5b (`~/maelstrom-v5`, `maelstrom-shadow-v5.service`, `--interval 45`):**
  - Regime permanente (polling primário via `clearinghouseState` peso 2 + `userFillsByTime` apenas em mudança de posição ou varredura de 10 min): **~`96–110` peso/min (~8–9%)**.
  - Teto duro configurado no `ProbeClient` da v5b: `V5_MAX_WEIGHT_PER_MINUTE = 340` com `RESERVED_WEIGHT = 120` → **máximo efetivo de `220` peso/min (18,3% do limite)**, garantindo soma máxima `804 + 220 = 1.024 < 1.200` mesmo na partida e `backoff_if_limited` de `65 s` caso ocorra 429.

---

## Limitações honestas

1. **Viés de sobrevivência residual:** embora não exija `month_pnl > 0` (4 dos 10 do Principal estão negativos nos últimos 30 dias em perps, reduzindo o viés de "comprar topo recente"), partir do leaderboard atual com `allTime` PnL ≥ US$ 50 mil ainda seleciona sobreviventes.
2. **Amostragem de `perpAllTime`:** ~85–90 pontos por conta; retornos mensais usam os pontos disponíveis em cada mês UTC completo.
3. **Poder estatístico:** 14–30 dias com 10 + 10 contas (~159 ciclos/mês projetados no Principal) testam ordem de grandeza, execução no `l2Book` real e comparação direta contra a v4 no mesmo período, não prova definitiva multi-regime.
