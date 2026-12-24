---
titulo: "Mercados HIP-3 na Hyperliquid — Mapa e Sondagem de Ineficiências"
tipo: wiki
status: draft
atualizado: 2026-12-24
decisoes: []
supersede: []
---

# Mercados HIP-3 na Hyperliquid — Mapa e Sondagem de Ineficiências

Retrato dos perps HIP-3 (criados por terceiros) em 2026-12-23. Três teses de ineficiência estrutural foram sondadas, e nenhuma sobreviveu a custo e liquidez.

**Sonda exploratória de só leitura, feita a pedido do fundador em 2026-12-23:** 93 consultas gratuitas `/info`, todas HTTP 200, peso 5.142, desta máquina local e sem tocar na OCI. Os brutos (74 arquivos, 16 MB) ficam fora do git em `raw/processed/2026-12-23-hyperliquid-hip3-probe/raw/`, com [`manifest.json`](../raw/processed/2026-12-23-hyperliquid-hip3-probe/manifest.json) e [`requests.json`](../raw/processed/2026-12-23-hyperliquid-hip3-probe/requests.json). As contas foram ad hoc, sem plano pré-registrado. Não é teste de estratégia, recomendação nem aprovação de produto. Subordinado a D-009.

## Mapa (2026-12-23)
- **10 criadores, 6 mortos.** Felix, Ventuals, HyENA, Kinetiq (`km`), ABCDEx e dreamcash têm todos os mercados delistados.
- **Vivos:**
  - **xyz:** 140 mercados, US$ 2,5 bi de volume em 24 h e US$ 4,3 bi de OI;
  - **io:** 26 mercados, US$ 42 mi;
  - **para:** 34 mercados, US$ 5,5 mi;
  - **mkts:** 1 mercado.
- **Colateral:** USDC nos quatro vivos. Os mortos usavam USDH, USDe ou USDT0.
- **Taxas:**
  - `deployerFeeScale` = 1,0 em todos os mercados olhados. Pela documentação oficial, a fatia do criador vai de 0% a 300% da taxa base (até 100% em *growth mode*), e acima de 100% a taxa do protocolo sobe junto. Sem *growth mode*, isso dá o **dobro da taxa de um perp normal** (0,09% taker).
  - **Correção de 2026-12-24:** 134 dos 140 mercados do xyz estão em *growth mode*, que corta 90% da taxa pela [documentação oficial](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees). O taker paga **0,009%** por lado, 5× menos que num perp nativo. O ouro é exceção. A versão anterior dizia que o desconto não estava documentado e usava o dobro da taxa.
- **Margem:** independente por criador ("each perp dex features independent margining, order books, and deployer settings"). Arbitrar entre criadores prende capital dos dois lados, como em duas exchanges. Alguns mercados só aceitam margem isolada (`noCross`, `strictIsolated`).
- **Liquidez:**
  - xyz: spread de 0,1 a 0,7 bps, US$ 0,5 a 7 mi a ±10 bps;
  - io e para: spread de 1,5 a 6,7 bps, US$ 9 mil a 900 mil.
- **Mesmo ativo em mais de um criador:** 34 casos, quase todos entre xyz e io.

## Teses sondadas
- **Funding persistente de um lado: existe, mas é pequeno.**
  - Nas ações, quem está comprado paga de 2% a 12% a.a., como custo de financiamento; o xyz usa multiplicador de *funding* 0,5.
  - O io cobrou de forma consistente **3,5% a 5% a.a. a mais** que o xyz no mesmo ativo (NVDA, SNDK, MU, GOOGL, META, em 30 dias). É pouco, com capital preso nos dois criadores e livro raso no io.
- **Diferença de preço entre criadores: não paga as 4 pernas.**
  - xyz × io: mediana de 3 a 7 bps e percentil 90 de 9 a 31 bps (1 h, até ~200 dias).
  - Com ~9 bps por lado, seria preciso passar de ~36 bps. **Com a taxa corrigida (0,9 bp), são ~4 bps de taxa**, mais o spread do io (1,5 a 6,7 bps) e o capital preso nos dois lados. **Refeita em 2026-12-24 ([D-030](../DECISIONS.md)): MORRE.** Antes de qualquer custo, a diferença capturada uma hora depois é ~0 bp por operação ([relatório](../raw/processed/2026-12-24-hip3-xyz-io-report.md)).
  - Anthropic pré-IPO (xyz:ANT, US$ 543 mi por dia, contra io e para): quem está comprado recebe 10% a 23% a.a., mas é aposta direcional, com preço do próprio criador.
- **Bolsa fechada: ruído que muda de regime.**
  - Madrugada de dia útil: nada.
  - Fim de semana nas ações e índices do xyz: nos 28 fins de semana de jun–dez/2026, segunda-feira continuou o movimento do fim de semana (+45 bps por evento, 60% de acerto). Nos 34 anteriores (out/2025–jun/2026, velas de 4 h), aconteceu o contrário (−40 bps, 39%). Os dois com t ≈ ±1,4.

## Checagens descartadas na mesma rodada (zero consultas)
- **Picos de *funding* por hora** (≥ 0,10%/h) duram ~1 dia e pagam ~1,4% em 24 h, mas:
  - 94% dos eventos são negativos;
  - sem proteção, a queda de preço come o *funding* (mediana −0,8% no total);
  - com proteção no perp da Binance, o ganho some (−0,07%), porque a Binance paga o mesmo;
  - o lado positivo, que daria para proteger com spot, rende ~0,25%, sem pagar a ida e volta.
- **Pré-lançamento:** 18 moedas listadas na Hyperliquid antes da Binance tiveram mediana de −7% nos 30 dias seguintes, com dispersão enorme (de −53% a +180%). Sem ineficiência clara.

## Leitura
Onde há volume (xyz), o preço já é eficiente. Onde há ineficiência (io, para, pré-IPO), a liquidez é minúscula ou o risco é direcional. O HIP-3 é menos arbitrado que os perps grandes, e a leitura original, de que não pagava a taxa, usou uma taxa 10× maior que a real na maioria dos mercados. Refeita a conta de xyz × io, a tese morre mesmo assim (ver acima). A referência de retorno por risco continua sendo o HLP: +17% a.a. com queda máxima abaixo de 1%, no [teste do índice de vaults](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md).

## Fonte
Sonda de 2026-12-23: `perpDexs`, `spotMeta`, `metaAndAssetCtxs` por criador, `fundingHistory` de 30 dias e velas de 1 h e 4 h de 21 mercados, e `l2Book` de 9. Documentação oficial do HIP-3 (gitbook da Hyperliquid), consultada no mesmo dia.

## Páginas relacionadas
- [Motor Consolidado Multi-Bloco](motor-consolidado-multibloco-hyperliquid.md)
- [Vaults de Referência](vaults-referencia-hyperliquid.md)
- [Monetização Hyperliquid](monetizacao-hyperliquid.md)
