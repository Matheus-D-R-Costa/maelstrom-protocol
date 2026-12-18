# Forward shadow — Etapa 1 v2 (Opção 2: giro mínimo/máximo + ranking por PnL absoluto)

## Resultado

Lista **v2 congelada em 2026-12-18T18:21:30Z**, mas de novo **abaixo da meta**: **Principal = 4 traders (meta 10)**, Controle = 10, estritamente disjuntos. Os 120 candidatos permitidos foram esgotados (497 chamadas, **0 429**, R$ 0) sem relaxar nenhum filtro. A v1 ([relatório](2026-12-18-hyperliquid-shadow-select-report.md), 2 + 10) fica preservada. Somente leitura; D-007/D-009 intactos.

- Congelado: [shadow-watchlist-v2.json](../../plans/2026-12-18-hyperliquid-shadow-watchlist-v2.json), SHA-256 `038d941bf626955e8aa3663d2e75fb3c1558ed3165d44ee6093e7986fabb5bad` (corpo JSON canônico sem o campo `sha256`). Evidência: [candidates.json](2026-12-18-hyperliquid-shadow-select-v2/candidates.json), [fills 30d](2026-12-18-hyperliquid-shadow-select-v2/fills-30d.json.gz).

## Funil

| Etapa | Contas |
|---|---:|
| Leaderboard hoje | 48.299 |
| `accountValue` ≥ US$ 10 mil, volume 30d ≥ US$ 10 mil e **0,5 ≤ volume 30d/`accountValue` ≤ 30** | 5.520 |
| `allTime` PnL ≥ US$ 25 mil, ROI em (0, 10], `month` PnL > 0 | 1.446 |
| Candidatos avaliados em ordem de `allTime` PnL decrescente (teto 120) | 120 |
| Aprovados nos filtros de copiabilidade (inalterados) | **4** |

Reprovações entre os 120 (somam mais de 120, pois se acumulam): 103 sem swing suficiente (23 só por isso), **61 HFT** (inclui **47 que estouraram o teto de 3 páginas de fills**, ou seja, mais fills do que a API entrega em 30 dias), 42 com saltos de `startPosition`, 29 sem perp nativo, 2 hedger, 0 martingale. Ordenar por PnL absoluto sobe as maiores contas do leaderboard, que em boa parte são market makers/bots/vaults de alto giro: o funil agora esbarra em HFT em vez de inatividade. 68 dos 120 tinham 0 ciclos fechados nos 30 dias de perps nativos.

## Watchlist Principal (4)

| # | Endereço | accountValue US$ | allTime PnL US$ | ROI | month PnL US$ | Hold mediano | Ciclos | Fills/dia | Ativos | Pos. abertas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | `0xfce053a5e461683454bf37ad66d20344c0e3f4c0` | 4.810.165 | 12.755.980 | 777% | 1.143.513 | 12,6 h | 7 | 23,5 | BTC, HYPE | 1 |
| 2 | `0x2fe21fc5130e953b862d4a6048cfd016ecf3974d` | 9.802.573 | 6.396.791 | 172% | 7.580 | 13,9 h | 18 | 88,1 | BTC, HYPE, NEAR | 1 |
| 3 | `0x47a127f496d001f187ac65fc24852274dc51d080` | 5.388.035 | 6.020.414 | 170% | 17.741 | 2,8 h | 3 | 13,4 | BTC, ETH, ZEC | 0 |
| 4 | `0x3ca146d2692f61746a28fa926dc9d18086ce37c6` | 801.015 | 5.089.562 | 518% | 70.216 | 19,4 h | 25 | 58,3 | 65 ativos (AAVE … kSHIB; BTC, ETH, SOL, HYPE entre eles) | **66** |

**Ressalvas de copiabilidade que os filtros não pegam:** o nº 4 opera 65 perps e tem **66 posições abertas hoje**, com 58 fills/dia: perfil de carteira/bot diversificado; com teto de 4 posições globais e 1 por trader o shadow só consegue seguir uma fração dos sinais dele. Os nº 2 e 4 estão perto do limite de 100 fills/dia. O nº 3 tem hold mediano de 2,8 h e só 3 ciclos (limite mínimo). Os ROIs de 518–777% sugerem depósitos/saques no meio do histórico (o teto de 10 não os distingue).

## Grupo Controle (10, seed 20261218, 54 contas sorteadas até fechar 10; sem filtro de PnL)

| # | Endereço | accountValue US$ | allTime PnL US$ | ROI | month PnL US$ | Hold mediano | Ciclos | Fills/dia | Ativos | Pos. abertas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | `0x4c7fe7f32f81bca54db488325127f9f08f51f46a` | 22.581 | 6.812 | 18% | −3.929 | 20,6 h | 7 | 5,7 | HYPE, NEAR | 1 |
| 2 | `0x39be8fad61f5fa0cdfa2fc97c30a59833f58705d` | 2.163.588 | 1.060.842 | 50% | 342.359 | 265,9 h | 3 | 59,9 | 29 ativos | 39 |
| 3 | `0x727713ddd3bf708e82edfe0ea22b398853ac1cf2` | 85.012 | 62.532 | 52% | 1.963 | 1,6 h | 28 | 11,4 | 15 ativos | 4 |
| 4 | `0xcb44a705a86ce19ea5e0b0c67f1a9df24436d1f6` | 35.621 | −19.835 | −3% | 4.843 | 13,5 h | 8 | 16,3 | 23 ativos | 14 |
| 5 | `0x1c1083dd783fd00cfb6be64a6af65cb6198775b9` | 64.740 | 5.340 | 9% | −4.468 | 2,6 h | 7 | 6,0 | BTC, DOGE, ETH, SOL, SUI, XRP, ZEC | 3 |
| 6 | `0x23af0812f56418afafd9de8837f901145f8d4b25` | 105.156 | 5.267 | 5% | 13.240 | 28,2 h | 3 | 39,9 | FARTCOIN, HYPE, PUMP, PURR, ZEC | 5 |
| 7 | `0xf4f506324b1314d8c992d2a80d08979183e04b68` | 335.124 | −152.874 | −27% | 35.029 | 52,1 h | 3 | 19,3 | BTC, HYPE | 1 |
| 8 | `0xfeca598e3909b1c5574b4d77828d40a75cc57fd4` | 144.759 | 139.837 | 59% | 18.474 | 9,3 h | 22 | 27,4 | 10 ativos | 1 |
| 9 | `0xeabc014f8d6661805fb4d1033640707ef44a8c75` | 205.246 | −27.148 | −16% | −101.176 | 46,9 h | 11 | 40,4 | BTC, HYPE, JUP, VIRTUAL, ZEC | 1 |
| 10 | `0x99d0c9540f5103ea463439b2d57739c2a75c30a3` | 177.834 | 316.831 | 558% | 135.492 | 47,5 h | 6 | 30,0 | BTC, LTC, XMR | 2 |

Disjunção Principal × Controle verificada em código (assert antes de gravar) e na lista: interseção vazia. O controle tem 3 contas com `allTime` PnL negativo e é bem mais pobre em PnL que o Principal, como esperado, mas **o grupo é mais cru que o Principal em tamanho de conta** (mediana ~US$ 140 mil contra US$ 5 milhões); a comparação futura mistura seleção por PnL com seleção por tamanho.

## Limitações e decisão

Com 4 traders, o poder estatístico do shadow continua baixo: 14 dias de 4 traders é no máximo um teste de pipeline e de ordem de grandeza. Sem autorização para ampliar o teto de 120 ou mudar regras, não fiz mais nada. Se quiser mais traders, as alavancas são: subir `MAX_CANDIDATES` (cada candidato custa ~4 chamadas e ~20 s no limitador), ou aceitar mais de 3 páginas de fills por conta para destravar parte dos 47 "HFT por teto de paginação" (muitos são HFT real; o teto de 3 páginas não distingue). Ambos são mudanças de regra que ficam com você.

Vieses herdados: leaderboard é fotografia atual (sobrevivência); pode incluir vaults e subcontas; `allTime` mistura depósitos/saques e spot; HIP-3 fora.
