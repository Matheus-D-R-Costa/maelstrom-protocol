# Forward shadow — Etapa 1 v4 (teto de 300 candidatos)

## Resultado

Lista **v4 congelada em 2026-12-18T19:09:02Z**: **Principal = 10** e **Controle = 10**, estritamente disjuntos. Único parâmetro alterado em relação à v3: `MAX_CANDIDATES`, de 100 para 300. Todos os filtros (inclusive ≥ 3 ciclos fechados e ≤ 10 posições abertas), a faixa de tamanho/giro e os critérios do Principal ficam idênticos (verificado: os `params` v3 × v4 diferem só em `MAX_CANDIDATES`). v1, v2 e v3 preservadas. Somente leitura; D-007/D-009 intactos.

- Congelado: [shadow-watchlist-v4.json](../../plans/2026-12-18-hyperliquid-shadow-watchlist-v4.json), SHA-256 `44492a02faf4437477bf402421bb85fa5188cf7e959d1f339ef7a5568cc9f704` (corpo JSON canônico sem o campo `sha256`). Evidência: [candidates.json](2026-12-18-hyperliquid-shadow-select-v4/candidates.json), [fills 30d](2026-12-18-hyperliquid-shadow-select-v4/fills-30d.json.gz).
- Foram avaliados **133 candidatos** em ordem de `allTime` PnL decrescente até fechar 10 (o teto de 300 não foi atingido). 110 endereços vieram do cache de hoje (v1/v2/v3), cortados para a nova janela de 30 dias (defasagem de até ~1 h no fim da janela deles). Os 100 primeiros reproduzem exatamente os 4 aprovados da v3; os outros 6 estão nas posições 108–133 do ranking (aprovados nas posições 10, 68, 85, 95, 108, 110, 111, 112, 121 e 133).

## Funil

| Etapa | Contas |
|---|---:|
| Leaderboard hoje | 48.299 |
| US$ 25 mil ≤ `accountValue` ≤ US$ 5 mi, volume 30d ≥ US$ 25 mil, 0,5 ≤ volume 30d/`accountValue` ≤ 30 | 4.872 |
| Principal elegível: `allTime` PnL ≥ US$ 50 mil, ROI em (0, 10], `month` PnL > 0 | 1.063 |
| Avaliados (de 300 permitidos) | 133 |
| Aprovados nos filtros de copiabilidade (inalterados) | **10** (7,5%) |

Reprovações entre os 133 (acumulam): 107 swing, 45 HFT (28 contas com teto de paginação estourado), 36 saltos de `startPosition`, 26 sem perp nativo, 19 com mais de 10 posições abertas, 0 martingale/hedger.

## Watchlist Principal (10)

| # | Endereço | accountValue US$ | allTime PnL US$ | ROI | month PnL US$ | Hold mediano | Ciclos | Fills/dia | Ativos | Pos. abertas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | `0xfce053a5e461683454bf37ad66d20344c0e3f4c0` | 4.810.165 | 12.755.980 | 777% | 1.143.513 | 12.6 h | 7 | 23.5 | BTC, HYPE | 1 |
| 2 | `0xd0640fcb1ef5ac385b57701c5ef7030331c8d80b` | 177.641 | 2.778.128 | 699% | 1.294 | 8.4 h | 6 | 18.5 | HYPE | 0 |
| 3 | `0x2ac4880624dae9e823874d65e43bfeba97fc61b5` | 348.561 | 2.193.702 | 350% | 61.286 | 7.3 h | 3 | 8.4 | BTC, HYPE, SOL, VVV, ZEC, kPEPE | 4 |
| 4 | `0xd10e2b1b66001bd4086d61e43e836ab9c168fd9a` | 1.654.745 | 1.953.997 | 941% | 151.838 | 53.4 h | 4 | 55.8 | HYPE, LIT, ZEC | 1 |
| 5 | `0x2a21cc5d8bcaa0d10078c99606b03ee46c58817d` | 254.927 | 1.669.222 | 708% | 27.089 | 7.3 h | 10 | 33.5 | HYPE | 0 |
| 6 | `0x36f5e448c9cf0032551e58919cf4eabefcd742c1` | 3.902.761 | 1.661.178 | 41% | 194.788 | 6.2 h | 9 | 20.4 | ALGO, BTC, GRASS, HYPE, LIT, STRK, ZEC | 2 |
| 7 | `0x866d4903b256ce7e7caac46a91e83128bb0fd6e1` | 2.211.795 | 1.656.260 | 238% | 37.682 | 45.0 h | 4 | 72.8 | AERO, BTC, ETH, LIT, ZRO | 0 |
| 8 | `0x21eaaee21905a7b9fbbb093caba2ee27fc1e9352` | 1.778.805 | 1.635.351 | 102% | 364.389 | 40.7 h | 8 | 44.8 | BTC, ENA, GRASS, LIT, ZEC | 5 |
| 9 | `0x5db22b067c3ec6a8435ec37555abeab44cd58a21` | 1.014.478 | 1.500.096 | 103% | 617.013 | 218.9 h | 7 | 34.6 | BTC, HYPE, JUP, PYTH, UNI, WLFI | 1 |
| 10 | `0x825714bae8bd60162bb14a04bb2183d00b3d00c9` | 65.518 | 1.362.766 | 33% | 3.441 | 27.9 h | 3 | 6.4 | ETH, HYPE, ZEC | 1 |

## Grupo Controle (10, seed 20261218, sem filtro de PnL, mesma faixa)

| # | Endereço | accountValue US$ | allTime PnL US$ | ROI | month PnL US$ | Hold mediano | Ciclos | Fills/dia | Ativos | Pos. abertas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | `0x4e9c90507f1d6cde59a8e1aa5a952a040ff9988a` | 158.034 | −102.962 | −36% | 13.884 | 1.9 h | 3 | 4.1 | BTC, HYPE, ZEC | 0 |
| 2 | `0x9302d35786643f680b617b03bcde983db6a7319d` | 39.448 | −7.821 | −7% | −474 | 3.1 h | 27 | 11.1 | 18 ativos (ADA, APT, ARB, ATOM, BTC …) | 1 |
| 3 | `0x9237794d8e5c6eb247b20f2e5edd9ad5f530d8ec` | 253.255 | 1.562.396 | 101% | −10.324 | 3.2 h | 5 | 13.5 | BTC, ETH | 1 |
| 4 | `0x03ed2f4e42d6752fc8922d129ea6dc6f5ce395da` | 159.763 | 26.888 | 20% | 4.583 | 2.7 h | 7 | 5.1 | AERO, BTC, ENA, ETH, ETHFI, HYPE, LIT, PENDLE | 7 |
| 5 | `0x5eeb5a0cb514bf3843d5f1c24752ee0e3b08f46c` | 68.645 | 19.699 | 39% | 48.428 | 46.7 h | 3 | 9.1 | BTC, UNI | 1 |
| 6 | `0x45d5d5c077550fbe5de3bc261e3dd1a4a5d1aba1` | 139.019 | 94.020 | 157% | 54.814 | 21.0 h | 3 | 7.0 | BTC | 0 |
| 7 | `0x26ff915cd4cee8e5ba03145f85f693d2c55a3eaf` | 101.452 | 36.639 | 12% | −2.572 | 9.0 h | 4 | 9.3 | BTC, HYPE | 1 |
| 8 | `0xaf9eb4f8f69c41cc260dcaec145be88fb6b05c49` | 87.321 | 42.847 | 60% | −4.629 | 3.9 h | 44 | 16.8 | BTC, ETH, HYPE, PUMP, SOL, XTEN, ZEC | 1 |
| 9 | `0x25184873ff3a97fe6c3c08dbd0f3b8dfb2c60e78` | 48.197 | −27.509 | −36% | −5.261 | 23.0 h | 3 | 1.3 | BTC | 1 |
| 10 | `0xfb84d3220e098bf5e5a857c90216653fed7af529` | 52.590 | −10.406 | −17% | 6.614 | 246.5 h | 3 | 6.3 | BCH, BNB, BTC, ETH, SOL, TRX, XRP | 7 |

O Controle difere do da v3 porque o pool sorteado agora exclui os 10 novos do Principal (o embaralhamento de seed fixa roda sobre outro pool). Foram sorteadas 39 contas até fechar 10 (26 swing, 8 sem perp nativo, 5 HFT, 5 saltos, 1 martingale). Interseção com o Principal: vazia (assert no código antes de gravar).

## O que olhar antes de ligar

- **Mediana de `accountValue` ainda difere:** Principal ~US$ 1,33 mi × Controle ~US$ 94 mil, porque o Principal é ordenado por PnL acumulado. A comparação futura mistura seleção por PnL com seleção por tamanho.
- **Ciclos e giro:** 2 dos 10 do Principal têm só 3 ciclos (o mínimo); fills/dia de 6 a 73 (nenhum perto do teto de 100 além do nº 7). Cinco têm ROI `allTime` acima de 300%, sinal provável de depósitos/saques no histórico.
- **Só 7,5% dos avaliados passam:** os 10 são os que ainda negociam perps nativos o bastante; os aprovados das posições 108–133 do ranking têm PnL acumulado menor que o topo, então o "Principal" é menos elitista do que a ordem sugere.
- O shadow segue 1 posição por trader e 4 globais, então traders com mais posições abertas hoje terão parte dos sinais barrados.

## Limitações

Leaderboard atual (sobrevivência), possíveis vaults/subcontas, `allTime` mistura depósitos/saques e spot, HIP-3 fora, hold/martingale/hedger são proxies por fills. 14–30 dias com 10 + 10 traders ainda dão baixo poder estatístico: é um teste de pipeline e de ordem de grandeza, não prova de edge.
