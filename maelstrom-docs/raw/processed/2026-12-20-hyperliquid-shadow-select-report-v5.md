# Forward shadow — Etapa 1 v5 (consistência `perpAllTime` + filtros anti-hedge)

## Resultado e parada por pré-registro

Execução única realizada em **2026-12-20T22:22Z–22:34Z** (`477` chamadas `/info`, **`0` erros HTTP 429**, `rate_limited: false`).

**Resultado: PARADA HONESTA SEM CONGELAMENTO (`5` aprovados no Principal < mínimo pré-registrado `MIN_PRINCIPAL_ACCEPT = 6`).**

Conforme a regra estrita de pré-registro (*"Rode a seleção UMA vez. Proibido ajustar limiares depois de ver candidatos ou resultados. Se passarem menos de 6, PARE e reporte sem relaxar nada"*), nenhum limiar foi relaxado, nenhuma segunda execução foi disparada e `plans/2026-12-20-hyperliquid-shadow-watchlist-v5.json` **não foi gerada**. Todas as evidências brutas da execução única estão preservadas em [candidates.json](2026-12-20-hyperliquid-shadow-select-v5/candidates.json) e [requests.json](2026-12-20-hyperliquid-shadow-select-v5/requests.json). A [watchlist v4](../../plans/2026-12-18-hyperliquid-shadow-watchlist-v4.json) e seus artefatos permanecem 100% intactos.

---

## Funil da execução única

| Etapa | Contas | Observação |
|---|---:|---|
| Leaderboard público hoje | 48.442 | `stats-data.hyperliquid.xyz/Mainnet/leaderboard` |
| `stage1_size_active` (US$ 25 mil–5 mi, vol 30d ≥ US$ 25 mil, giro 0,5–30×) | 4.892 | Faixa base idêntica para Principal e Controle |
| `stage1_perf_eligible` (`allTime` PnL ≥ US$ 50 mil) | 1.971 | Sem corte por ROI/`month` do leaderboard (misturam spot e saques) |
| Etapa 2 — Avaliados em `portfolio` (`perpAllTime` puro) | **400** | Teto `MAX_PORTFOLIO_CANDIDATES = 400` (top 20,3% de `stage1_perf`) |
| Etapa 2 — Aprovados em consistência mensal de perps | **30** (7,5%) | ≥ 12 meses completos, ≥ 60% meses `+`, mediana > 0, PnL 12m > 0, melhor mês ≤ 50% |
| Etapa 3 — Avaliados em copiabilidade (`clearinghouseState` + fills 30d) | **30** | Em ordem decrescente de `consistency_score` |
| Etapa 3 — Aprovados em todos os filtros da v5 | **5** (16,7% dos 30; **1,25%** dos 400) | Abaixo de `MIN_PRINCIPAL_ACCEPT = 6` → parada obrigatória |
| Etapa 4 — Controle pareado `[0,5×, 2,0×]` | *não iniciada* | Interrompida pelo gate `< 6` no Principal |

### Motivos de reprovação (acumulam por conta)

1. **Etapa 2 — Consistência em `perpAllTime` (370 reprovados entre 400):**
   - `positive_fraction` (< 60% de meses positivos em perps): **228** (57,0%)
   - `best_month_share` (melhor mês > 50% do PnL de 12m, ou PnL 12m ≤ 0): **225** (56,3%)
   - `months` (< 12 meses completos com saldo perp médio ≥ US$ 10 mil): **158** (39,5%)
   - `median_return` (mediana mensal ≤ 0): **136** (34,0%)
   - `lookback_pnl` (PnL acumulado nos últimos 12 meses completos ≤ 0): **131** (32,8%)

2. **Etapa 3 — Copiabilidade e anti-hedge (25 reprovados entre os 30 consistentes):**
   - `swing` (< 5 ciclos fechados em 30d ou hold fora de `[1 h, 14 d]`): **22** *(19 tinham `< 5` ciclos fechados em 30d, sendo 18 com `< 3` ciclos; apenas 1 candidato — `0x166866a2`, 3 ciclos e hold 48,3 h — reprovou exclusivamente por `3 ≤ ciclos < 5`)*
   - `hedge_overlap` (> 10% do tempo posicionado com long e short simultâneos em 30d): **8**
   - `hft` (paginação 30d incompleta, > 100 fills/dia ou hold mediano < 60 min): **8**
   - `long_short_now` (posições long e short abertas simultaneamente no `clearinghouseState` atual): **7**
   - `positions` (> 3 posições abertas agora): **6**
   - `jumps` (saltos não explicados de `startPosition`): **6**
   - `no_native_fills` (sem fills de perpétuos nativos nos últimos 30d): **4**

---

## Os 5 candidatos aprovados no Principal

Ordenados por `consistency_score = median_month_ret / max(stdev_month_ret, 0.005)` exclusivamente sobre `perpAllTime`:

| # | Endereço | Na v4? | `accountValue` US$ | `perpAllTime` PnL US$ | `perpMonth` PnL US$ | Score | Meses | % Meses `+` | Mediana/mês | Melhor mês / 12m | Hold mediano | Ciclos 30d | Fills/dia | Overlap L/S | Pos. agora | Ativos 30d |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | `0x2a21cc5d8bcaa0d10078c99606b03ee46c58817d` | **Sim (#5)** | 240.844 | +135.479 | −1.642 | **0,262** | 14 | 78,6% | +12,12% | 46,2% | 4,2 h | 9 | 31,5 | 0,0% | `HYPE` (1) | HYPE |
| 2 | `0x3e6805e8694bb2b717a828c1bfa32df5d6580cc9` | Novo | 781.117 | +1.238.449 | +22.397 | **0,172** | 30 | 63,3% | +3,58% | 29,1% | 247,3 h | 7 | 24,6 | 0,0% | nenhuma (0) | BTC, INJ, JUP, PYTH, UNI, VVV, WLFI |
| 3 | `0x5db22b067c3ec6a8435ec37555abeab44cd58a21` | **Sim (#9)** | 1.002.774 | +1.489.791 | +595.728 | **0,112** | 15 | 66,7% | +9,03% | 40,8% | 233,8 h | 6 | 32,5 | 0,0% | `HYPE` (1) | BTC, HYPE, JUP, PYTH, UNI, WLFI |
| 4 | `0x1e5cf44f64a66dae56104ed91bf15f6147200ac1` | Novo | 324.870 | +424.447 | +37.932 | **0,110** | 23 | 82,6% | +5,71% | 48,4% | 28,6 h | 8 | 32,4 | 0,6% | nenhuma (0) | ETH, HYPE, PURR |
| 5 | `0x69b05701f8175c276ecd0138387a197948e240bb` | Novo | 524.007 | +810.271 | +75.607 | **0,062** | 17 | 70,6% | +7,02% | 26,0% | 12,9 h | 7 | 34,5 | 0,0% | `BTC` (1) | BTC, ZEC |

- **Pareamento de `accountValue` (Principal × Controle):** mediana dos 5 aprovados = **US$ 524.007** (faixa US$ 241 mil – US$ 1,00 mi). O sorteio pareado `[0,5×, 2,0×]` implementado em `pick_control` não chegou a rodar porque o funil parou legitimamente no gate `< 6` do Principal.
- **Concentração por ativo (5 aprovados):** `BTC` 3/5 (60%), `HYPE` 3/5 (60%), `JUP` 2/5, `PYTH` 2/5, `UNI` 2/5, `WLFI` 2/5, `ETH` 1/5, `INJ` 1/5, `PURR` 1/5, `VVV` 1/5, `ZEC` 1/5 — menor concentração em `HYPE` que a v4 (9/10 = 90%).

---

## Achado empírico central: auditoria dos 10 traders do Principal da v4 sob `perpAllTime`

Separar `perpAllTime` de `allTime` (spot + perps) validou diretamente a hipótese da v5: **8 dos 10 aprovados na v4 caíram** quando spot e carteiras *long/short* foram removidos:

| v4 # | Endereço | Resultado na v5 | Causa exata verificada |
|---:|---|---|---|
| #1 | `0xfce053a5…` | Fora do `stage1` | `accountValue` total (spot+perp) subiu para **US$ 5,38 mi** (> teto US$ 5 mi), embora o saldo perp seja ~US$ 961 mil (~US$ 4,42 mi em spot). |
| #2 | `0xd0640fcb…` | Reprovado (consistência) | `lookback_pnl <= 0`: em **perps puros**, perdeu dinheiro no acumulado dos últimos 12 meses (o lucro `allTime` vinha de spot/períodos antigos). |
| #3 | `0x2ac48806…` | Reprovado (consistência) | `best_month_share = 103,4%`: um único mês respondeu por >100% do lucro líquido de 12 meses em perps. |
| #4 | `0xd10e2b1b…` | Reprovado (consistência) | Só **48%** de meses positivos em perps, mediana mensal **negativa** e `best_month_share = 111,8%`. |
| **#5** | **`0x2a21cc5d…`** | **APROVADO (#1 v5)** | 14 meses perp, 78,6% positivos, mediana +12,12%/m, 9 ciclos, 0% overlap L/S. |
| #6 | `0x36f5e448…` | Reprovado (consistência) | Só **53%** de meses positivos em perps e `lookback_pnl <= 0` nos últimos 12 meses. |
| #7 | `0x866d4903…` | Reprovado (consistência) | Só **38%** de meses positivos em perps, mediana negativa e `best_month_share = 195,8%`. |
| #8 | `0x21eaaee2…` | Reprovado (anti-hedge) | Passou em consistência perp (67% meses `+`), mas reprovou nos **3 filtros anti-hedge**: `hedge_overlap`, `long_short_now` e `positions > 3`. |
| **#9** | **`0x5db22b06…`** | **APROVADO (#3 v5)** | 15 meses perp, 66,7% positivos, mediana +9,03%/m, 6 ciclos, 0% overlap L/S. |
| #10 | `0x825714ba…` | Reprovado (consistência) | Só **33%** de meses positivos em perps, mediana negativa e `best_month_share = 123,8%`. |

---

## Orçamento de requisições no mesmo IP (v4 + v5)

Limite documentado da Hyperliquid: **`1.200` de peso por minuto por IP**. Os dois processos não compartilham memória, portanto precisam caber com folga somados:

1. **Consumo atual da v4 (`--interval 30`):**
   - 2 rodadas/min × 20 chamadas `userFillsByTime` (peso 20–21) + `allMids` (peso 2) ≈ **`804` peso/min** (~67% do limite do IP).
2. **Consumo desenhado para a v5 (`--interval 45` + polling primário por estado):**
   - Em vez de chamar `userFillsByTime` (peso 20) para 20 contas toda rodada, a v5 consulta primeiro `clearinghouseState` (**peso 2**, 10× mais leve) e só chama `userFillsByTime` quando: (a) é a 1ª rodada após iniciar/reiniciar; (b) a assinatura `(coin, szi)` mudou; ou (c) completou `STATE_SAFETY_POLL_S = 600 s` (10 min) desde a última varredura de fills daquela conta.
   - **Regime permanente da v5:** `1,33 rodadas/min × (20 × 2 + 2)` ≈ **`56` peso/min** de estado/mids + `~40` peso/min médios da varredura de segurança de 10 min ≈ **`96–110` peso/min** (~8%–9% do limite de 1.200/min, muito abaixo da meta de ≤ 35%).
   - **Teto duro de rajada na v5 (partida / varredura):** `ProbeClient` da v5 usa `V5_MAX_WEIGHT_PER_MINUTE = 420` com `RESERVED_WEIGHT = 120` → **teto efetivo de `300` peso/min (25% do limite do IP)**. Mesmo no minuto inicial de partida, `804 (v4) + 300 (v5) = 1.104 < 1.200`.
   - **Resiliência a 429:** diferente da v4 (que encerra o loop ao primeiro 429), a v5 executa `backoff_if_limited` (aguarda `65 s`, limpa `rate_limited` e retoma sem derrubar o serviço).

---

## Parâmetros pré-registrados (`shadow_select.py` e `forward_shadow.py`)

| Constante | Valor | Papel |
|---|---:|---|
| `MIN_ACCOUNT_VALUE` / `MAX_ACCOUNT_VALUE` | `25.000` / `5.000.000` | Faixa de tamanho (leaderboard) |
| `MIN_ALLTIME_PNL` | `50.000` | Pré-filtro inicial do leaderboard |
| `MIN_MONTH_VOLUME` | `25.000` | Volume mínimo 30d |
| `MIN_MONTH_TURNOVER` / `MAX_MONTH_TURNOVER` | `0,5` / `30,0` | Giro 30d / `accountValue` |
| `MIN_MONTH_ACCOUNT_VALUE` | `10.000` | Piso de saldo perp médio mensal em `perpAllTime` |
| `MIN_ACTIVE_MONTHS` | `12` | Mínimo de meses completos em `perpAllTime` |
| `MIN_POSITIVE_MONTH_FRAC` | `0,60` | Fração mínima de meses com PnL perp > 0 |
| `LOOKBACK_MONTHS` / `MAX_BEST_MONTH_SHARE` | `12` / `0,50` | Anti-"um tiro de sorte" nos últimos 12 meses |
| `SCORE_VOL_FLOOR` | `0,005` | Piso de desvio mensal no escore `mediana / desvio` |
| `MAX_OPEN_POSITIONS` | `3` | Máx. posições abertas (seleção e guarda ao vivo) |
| `MIN_CLOSED_CYCLES` | `5` | Ciclos perp nativos fechados em 30d |
| `MAX_OPPOSITE_OVERLAP` | `0,10` | Máx. fração do tempo ativo com long e short juntos |
| `MAX_FILLS_PER_DAY` | `100,0` | Corte anti-HFT |
| `MIN_HOLD_MIN` / `MAX_HOLD_MIN` | `60` / `20.160` | Hold mediano entre 1 h e 14 dias |
| `MAX_PORTFOLIO_CANDIDATES` | `400` | Teto de contas avaliadas em `portfolio` *(gargalo principal)* |
| `PRINCIPAL_SIZE` / `MIN_PRINCIPAL_ACCEPT` | `10` / `6` | Meta e piso de aprovação do Principal |
| `CONTROL_PAIR_LOW` / `CONTROL_PAIR_HIGH` | `0,5` / `2,0` | Banda de pareamento de `accountValue` do Controle |
| `MIN_LEG_FRACTION` | `0,12` | Guarda ao vivo: perna ≥ 12% do livro bruto do alvo |
| `MAX_PER_COIN` | `2` | Máx. 2 posições na mesma moeda/direção por livro |
| `VARIANTS` | `1x_stop`, `1x_mirror`, `2x_stop` | 12 livros (`principal/control × 3 variantes × 3s/5s`) |
| `DEFAULT_INTERVAL_S` / `STATE_SAFETY_POLL_S` | `45 s` / `600 s` | Intervalo de estado e varredura de segurança de fills |
| `V5_MAX_WEIGHT_PER_MINUTE` | `420` (efetivo `300`) | Teto de peso/min da v5 no `ProbeClient` |
| `SEED` | `20261220` | Semente determinística do Controle |

---

## Limitações honestas e diagnóstico do gargalo

1. **Por que só saíram 5 aprovados:** `MAX_PORTFOLIO_CANDIDATES = 400` examinou apenas **20,3%** dos `1.971` elegíveis do `stage1_perf` (consumindo só `477` de `2.000` chamadas permitidas). Como `400 → 30 → 5` rendeu taxa final de `1,25%`, varrer os `1.971` elegíveis (~1.971 chamadas `portfolio`, ~25 min respeitando rate limit) projetaria ~20–25 candidatos consistentes aprovados sem afrouxar nenhum critério de qualidade.
2. **Distorção de `accountValue` no `stage1`:** o `accountValue` do arquivo público do leaderboard soma **spot + perps** (o que excluiu `0xfce053a5` em US$ 5,38 mi totais apesar de ter US$ 961 mil em perps). Só `clearinghouseState` / `perpAllTime` separam o saldo perp puro.
3. **Granularidade de `perpAllTime`:** a API retorna ~85–90 pontos ao longo da vida da conta (~1 ponto por semana no histórico antigo), portanto os retornos mensais medem janelas aproximadas pelas datas amostradas em cada mês UTC.
4. **Viés de sobrevivência e poder estatístico:** mesmo filtrando por `perpAllTime`, partir do leaderboard atual ainda carrega viés de sobrevivência, e `MIN_CLOSED_CYCLES = 5` em 30 dias corta traders macro legítimos que seguram posições por semanas.
