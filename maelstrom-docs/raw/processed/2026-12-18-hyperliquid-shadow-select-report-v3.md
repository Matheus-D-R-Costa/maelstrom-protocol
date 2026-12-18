# Forward shadow — Etapa 1 v3 (faixa de swing traders reais)

## Resultado

Lista **v3 congelada em 2026-12-18T19:03:47Z**: **Principal = 4 traders (meta 10)**, **Controle = 10**, disjuntos. O Controle fechou; o **Principal não**: os 100 candidatos permitidos foram esgotados com só 4 aprovados, sem relaxar nenhum filtro. v1 (2+10) e v2 (4+10) preservadas. Somente leitura; D-007/D-009 intactos.

- Congelado: [shadow-watchlist-v3.json](../../plans/2026-12-18-hyperliquid-shadow-watchlist-v3.json), SHA-256 `816b7b73406a4411ea37626c02f4b717072ab17863cd3e633644ceabc61fbd3d` (corpo JSON canônico sem o campo `sha256`). Evidência: [candidates.json](2026-12-18-hyperliquid-shadow-select-v3/candidates.json), [fills 30d](2026-12-18-hyperliquid-shadow-select-v3/fills-30d.json.gz).
- Houve duas execuções hoje; só a última (19:03Z) vale. A primeira (18:52Z, SHA `bdbe7955…`) fechou só 7 de 10 no Controle por um teto interno de 60 sorteios que eu tinha posto no script; elevei o teto para 250 (continua o mesmo sorteio com seed fixa) e refiz. Nenhuma regra mudou e o Principal (mesmos 4) não foi afetado. Os fills de 63–160 endereços vieram do cache de hoje (v1/v2/v3), cortados para a nova janela de 30 dias; pode haver defasagem de até ~1 h no fim da janela deles.

## Funil

| Etapa | Contas |
|---|---:|
| Leaderboard hoje | 48.299 |
| **US$ 25 mil ≤ `accountValue` ≤ US$ 5 mi**, volume 30d ≥ US$ 25 mil, **0,5 ≤ volume 30d/`accountValue` ≤ 30** (igual nos dois grupos) | 4.872 |
| Principal elegível: `allTime` PnL ≥ US$ 50 mil, ROI em (0, 10], `month` PnL > 0 | 1.063 |
| Candidatos avaliados por `allTime` PnL decrescente (teto 100) | 100 |
| Aprovados (filtros de copiabilidade inalterados + **≤ 10 posições abertas**) | **4** |

Reprovações entre os 100 candidatos (acumulam): **82 sem swing suficiente** (58 deles com **zero** ciclos fechados de perps nativos em 30 dias e 28 reprovados só por isso), 34 HFT (22 por teto de paginação), 32 com saltos de `startPosition`, 19 sem perp nativo, 15 com mais de 10 posições abertas (só 1 reprovado apenas por isso), 0 martingale/hedger. Controle: 68 sorteados, 10 aprovados (52 swing, 31 sem perp nativo, 13 HFT, 7 saltos, 3 posições).

**Diagnóstico:** cortar os Mega-Leviathans e o teto de 10 posições reduziu o HFT, mas o gargalo real é a regra **≥ 3 ciclos fechados em 30 dias com hold de 1 h a 14 dias**: contas com muito PnL acumulado costumam ter poucas posições longas, ou operar HIP-3/spot, ou estar paradas no mês. Os 4 aprovados são justamente as que ainda negociam o suficiente em perps nativos.

## Watchlist Principal (4)

| # | Endereço | accountValue US$ | allTime PnL US$ | ROI | month PnL US$ | Hold mediano | Ciclos | Fills/dia | Ativos | Pos. abertas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | `0xfce053a5e461683454bf37ad66d20344c0e3f4c0` | 4.810.165 | 12.755.980 | 777% | 1.143.513 | 12.6 h | 7 | 23.5 | BTC, HYPE | 1 |
| 2 | `0xd0640fcb1ef5ac385b57701c5ef7030331c8d80b` | 177.641 | 2.778.128 | 699% | 1.294 | 8.4 h | 6 | 18.5 | HYPE | 0 |
| 3 | `0x2ac4880624dae9e823874d65e43bfeba97fc61b5` | 348.561 | 2.193.702 | 350% | 61.286 | 7.3 h | 3 | 8.4 | BTC, HYPE, SOL, VVV, ZEC, kPEPE | 4 |
| 4 | `0xd10e2b1b66001bd4086d61e43e836ab9c168fd9a` | 1.654.745 | 1.953.997 | 941% | 151.838 | 53.4 h | 4 | 55.8 | HYPE, LIT, ZEC | 1 |

Só o nº 1 permanece da v2; os nº 2–4 são novos (a faixa de tamanho e de posições mudou quem entra). O nº 1 é uma conta de US$ 4,8 mi (perto do teto) com ROI de 777%, indício de depósitos/saques; o nº 4 tem 55,8 fills/dia e hold de 53 h; o nº 3 tem 4 posições abertas hoje e só 3 ciclos (limite mínimo).

## Grupo Controle (10, seed 20261218, sem filtro de PnL, mesma faixa)

| # | Endereço | accountValue US$ | allTime PnL US$ | ROI | month PnL US$ | Hold mediano | Ciclos | Fills/dia | Ativos | Pos. abertas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | `0x17af8637926288e2486e7e7488dfab335654cc9f` | 131.084 | 115.133 | 189% | −3.829 | 9.2 h | 37 | 7.7 | BTC, DOGE, ETH, HYPE, LIT, SOL, ZEC, kPEPE | 1 |
| 2 | `0x6e949cef90143ea4135a6235e15cf9bc5bd99dc5` | 59.458 | −84.201 | −59% | −4.808 | 11.8 h | 7 | 12.0 | ARB, BTC, HYPE, NEAR, ZEC | 0 |
| 3 | `0xe4c706778eacb5eb7263d5eccf20483f9e640595` | 115.359 | 39.069 | 51% | 18.532 | 48 h | 39 | 62.8 | 10 ativos (ADA, BNB, BTC, DOGE, ETH …) | 10 |
| 4 | `0x73bade8162e0fa995a2f7037deba9d094dec535f` | 145.319 | 42.252 | 15% | 11.016 | 24.4 h | 8 | 1.0 | 14 ativos (AAVE, ENA, HYPE, LIT, SOL …) | 0 |
| 5 | `0xd069391d85d6f47c1f916677a69159812d18350d` | 25.109 | 264.503 | 4.495% | 1.411 | 91.6 h | 4 | 6.9 | BTC, ETH, HYPE | 1 |
| 6 | `0xcd16d5c241153bb6095b92024de5f0e3f3f649a8` | 128.257 | −142.248 | −53% | −11.445 | 9.8 h | 9 | 2.3 | BTC | 0 |
| 7 | `0x925dfe0dd6beaf7191441cf66d95ac806995bd44` | 40.730 | 71.684 | 220% | 3.894 | 13.4 h | 3 | 2.4 | 10 ativos (APT, BTC, ETH, HYPE, SOL …) | 10 |
| 8 | `0x8659e828dcde4f529f703cab0c5a9787b41408dd` | 138.889 | 5.009 | 2% | 750 | 5.7 h | 10 | 3.5 | BTC, HYPE, SOL | 1 |
| 9 | `0xd66a63b4d938cf19ae7006109a37f3bb357dbe96` | 106.266 | −711.888 | −88% | −169.754 | 4.5 h | 31 | 22.6 | 31 ativos (ALGO, ARB, BERA, BIGTIME, BTC …) | 1 |
| 10 | `0x08f85d5d9292b14b0aa0bd096606cfb24c6e8ca1` | 379.712 | 176.548 | 23% | 119.109 | 47.4 h | 3 | 12.6 | BTC, HYPE, ZEC | 1 |

Interseção Principal × Controle: vazia (assert no código antes de gravar). Controle e Principal agora vêm da **mesma faixa de tamanho** (25 mil–5 mi), mas a **mediana de `accountValue` ainda difere** (Principal ~US$ 1,0 mi, Controle ~US$ 122 mil), porque o Principal é ordenado por PnL acumulado. O Controle inclui 3 contas com PnL acumulado negativo e uma de 4.495% de ROI (conta pequena com depósito).

## Limitações e decisão

Com 4 traders, o shadow de 14–30 dias é teste de pipeline e de ordem de grandeza, não de seleção × acaso. Para chegar a 10 no Principal seria preciso mudar uma regra (ex.: subir o teto de 100 candidatos, ou reduzir o mínimo de 3 ciclos fechados em 30 dias); ambas ficam com você. Vieses: leaderboard atual (sobrevivência), possíveis vaults/subcontas, `allTime` mistura depósitos/saques, HIP-3 fora.
