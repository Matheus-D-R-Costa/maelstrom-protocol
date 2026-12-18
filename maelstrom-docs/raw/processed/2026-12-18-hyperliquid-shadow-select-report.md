# Forward shadow — Etapa 1: triagem de longo prazo e congelamento

## Resultado

Watchlist **congelada hoje (2026-12-18T18:11:38Z)**, mas **o Principal tem só 2 traders, não 8–10**: dos 60 candidatos avaliados, apenas 2 passaram nos filtros de copiabilidade. O Grupo Controle fechou com 10. Nada foi relaxado para forçar o número. Dois traders não servem para comparar com o controle; o funil precisa de uma decisão sua (ver "Decisão pendente"). Somente leitura: sem chave, ordem, capital, API paga; D-007/D-009 intactos.

- Arquivo congelado: [shadow-watchlist.json](../../plans/2026-12-18-hyperliquid-shadow-watchlist.json) (timestamp UTC e `sha256` = `cfc2ad224ada8b5e2d4b0dd050f11ed029262878e683754c8ab3874dbfa3a218`, calculado sobre o corpo JSON canônico sem o campo `sha256`).
- Código: [shadow_select.py](../../../tools/hyperliquid/shadow_select.py) + [testes](../../../tools/hyperliquid/test_shadow_select.py); usa o `perp_fills()` corrigido do Gate 2 (ordem estável + cadeia `startPosition`, nunca `tid`).
- Custo: 1 download do leaderboard + 175 chamadas `/info` (30 dias de fills + `clearinghouseState`), **0 429**, R$ 0. Evidência: [candidates.json](2026-12-18-hyperliquid-shadow-select/candidates.json), [fills 30d](2026-12-18-hyperliquid-shadow-select/fills-30d.json.gz).

## Funil (regras fixadas no código antes de ver perfis)

| Etapa | Regra | Contas |
|---|---|---:|
| Leaderboard completo hoje | `stats-data.hyperliquid.xyz` (a lista tem 48.300 linhas; você citou 48.264) | 48.300 |
| Tamanho + atividade | `accountValue ≥ US$ 10 mil`, volume 30d ≥ US$ 10 mil e volume 30d/`accountValue` ≤ 30 (pré-triagem anti-HFT, igual nos dois grupos) | 6.709 |
| Performance de longo prazo | `allTime` PnL ≥ US$ 25 mil, `allTime` ROI em (0, 10] (corta ROI distorcido por depósito/saque), `month` PnL > 0 | **1.705** |
| Candidatos | Top 60 por `allTime` PnL ÷ `allTime` volume | 60 |
| Copiabilidade 30d (só perps cripto nativos; HIP-3 `xyz:`/`io:`, spot e `#` ignorados) | completo (sem teto de paginação), ≤ 100 fills/dia, hold mediano dos ciclos ≥ 60 min e ≤ 14 dias, ≥ 3 ciclos fechados, sem martingale, sem hedger/funding-only, **0 saltos de `startPosition`** | **2** |

Motivos de reprovação nos 60 (podem se somar): 58 sem swing suficiente (<3 ciclos fechados ou hold fora de 1 h–14 d), **26 sem nenhum fill de perp nativo nos 30 dias** (só HIP-3, spot, vault ou parados), 4 HFT/hold < 60 min, 1 com saltos de posição, 0 martingale/hedger. Ranquear por PnL/volume empurra para o topo contas que **operam pouco** (grandes ganhos com baixo giro), justamente as que não geram 3 ciclos em 30 dias. Esse é um viés do critério de ranking, não de código.

## Watchlist Principal (2)

| # | Endereço | accountValue US$ | allTime PnL US$ | allTime ROI | month PnL US$ | PnL/vol (bps) | Hold mediano | Ciclos | Fills/dia | Ativos | Posições abertas hoje |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | `0x400d21f078bb51482fa315606529e22274352d34` | 4.180.486 | 2.693.825 | 177% | 19.018 | 7040 | 11,1 h | 5 | 5,7 | BTC, HYPE | 1 |
| 2 | `0xb0691cda26a77820b80b6effe1b89b3f0db5af37` | 819.886 | 384.339 | 40% | 22.100 | 2207 | 19,3 h | 3 | 44,4 | HYPE | 0 |

## Grupo Controle (10, sorteio seed 20261218 sobre as 6.709 contas de tamanho+atividade, mesmos filtros de copiabilidade, **sem filtro de PnL**)

Foram sorteadas 23 contas até fechar 10 (reprovadas: 12 sem swing, 6 sem perp nativo, 3 HFT, 2 com saltos, 1 hedger).

| # | Endereço | accountValue US$ | allTime PnL US$ | allTime ROI | month PnL US$ | PnL/vol (bps) | Hold mediano | Ciclos | Fills/dia | Ativos | Pos. abertas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | `0x21eaaee21905a7b9fbbb093caba2ee27fc1e9352` | 1.774.167 | 1.630.653 | 101% | 359.692 | 141 | 40,7 h | 8 | 44,8 | BTC, ENA, GRASS, LIT, ZEC | 5 |
| 2 | `0xa991c1e5f0e74e345fc1d405f6b376ecd113e321` | 292.432 | −110.557 | −30% | −110.565 | −283 | 7,8 h | 3 | 6,3 | BTC | 1 |
| 3 | `0x712d331a9012dece9bb6d55ce6db54ed3795a4ae` | 183.293 | −82.560 | −62% | −5.153 | −83 | 42,0 h | 4 | 4,9 | BTC, NEAR | 0 |
| 4 | `0x27aef25d774abc98ed55ec926c3e1461eca4184a` | 28.728 | −425.600 | −94% | −1.956 | −23 | 4,7 h | 3 | 3,5 | BTC, HYPE | 1 |
| 5 | `0x2a21cc5d8bcaa0d10078c99606b03ee46c58817d` | 255.311 | 1.669.607 | 708% | 27.285 | 201 | 7,3 h | 10 | 33,5 | HYPE | 0 |
| 6 | `0xa6bde2bb456610730be4279cb14d75635543f781` | 28.014 | 492.014 | 158% | −12.018 | 59 | 133,3 h | 6 | 1,3 | BTC, ETH, HYPE, SOL | 3 |
| 7 | `0xa1654cd855e60d55f8065ff22b450f657b159d41` | 475.107 | 159.852 | 51% | 77.617 | 24 | 1,8 h | 26 | 54,1 | BTC, ETH, PUMP, VVV, ZEC | 0 |
| 8 | `0x1636542fa2ed61cfed3fddf758bd824f904c0bca` | 108.377 | 50.993 | 85% | 32.363 | 25 | 1,3 h | 3 | 3,8 | ETH | 1 |
| 9 | `0x2c39986db74c1e57ab6317a37420b1a602597d26` | 12.453 | 1.456 | 13% | −558 | 1 | 7,1 h | 12 | 2,3 | BTC, HYPE, LIT, SOL, ZEC, ZRO | 0 |
| 10 | `0x4652ee2e7bb7d53467fced01e3df8ded989795ae` | 352.530 | −12.538 | −10% | 19.906 | −27 | 9,0 h | 20 | 6,9 | APT, ARB, BTC, ETH, ETHFI, HYPE, LINEA, OP, S, STRK | 5 |

O controle tem 5 contas com `allTime` PnL negativo e 5 positivas; vários teriam passado ao Principal se tivessem entrado no top 60 por PnL/volume (ex.: o nº 1 e o nº 5). Isso confirma que o ranking por PnL/volume, e não os filtros de copiabilidade, é o gargalo.

## Decisão pendente

Com 2 traders no Principal, o forward shadow não consegue distinguir seleção de acaso. Opções, todas mantendo os filtros de copiabilidade como estão:

1. **Estender o funil**: avaliar candidatos além do 60º, na mesma ordem PnL/volume, até 10 passarem (ou um teto, ex. 300 candidatos ≈ 600 chamadas, ~10 min). Nova congelada, novo SHA. Muda só a regra "top 60", não os filtros.
2. **Trocar o critério de ranking** (ex.: `allTime` PnL absoluto dentro de uma faixa de giro, em vez de PnL/volume), que não favorece contas inativas. É uma mudança de regra, a fazer antes de ver os novos perfis.
3. **Seguir com 2 + 10** como piloto de infraestrutura apenas (sem conclusão estatística).

## Limitações

Leaderboard é fotografia atual (sobrevivência), pode incluir vaults/subcontas; `allTime` mistura depósitos/saques e spot; hold, martingale e hedger são proxies por fills; 30 dias de fills vêm da API pública; HIP-3 foi excluído por saltos de posição (limitação de dados, não julgamento do trader); "0 saltos" é rigoroso e pode cortar traders válidos.

## Forward shadow

[forward_shadow.py](../../../tools/hyperliquid/forward_shadow.py) e [testes](../../../tools/hyperliquid/test_forward_shadow.py) prontos (9 testes) e testados com um smoke ao vivo de 2 rodadas; **não há processo rodando**. Ver o resumo da implementação na resposta ao pedido.
