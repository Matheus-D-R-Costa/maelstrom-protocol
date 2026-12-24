---
titulo: "Vaults de Referência na Hyperliquid — Panorama e Estratégias"
tipo: wiki
status: draft
atualizado: 2026-12-24
decisoes: [D-023, D-027, D-028]
supersede: []
---

# Vaults de Referência na Hyperliquid — Panorama e Estratégias

Retrato empírico do ecossistema de Vaults da Hyperliquid em 2026-12-22: distribuição de retornos, barra real de mercado e composição ao vivo dos maiores vaults independentes com lucro acumulado positivo.

**Consulta exploratória somente leitura feita a pedido do fundador em 2026-12-22 (1 download de `stats-data.hyperliquid.xyz/Mainnet/vaults` + 8 chamadas leves `vaultDetails`/`clearinghouseState` desta máquina local, R$ 0). Não constitui recomendação de investimento, prova de persistência nem aprovação de produto.** Subordinado a D-009.

## Panorama do ecossistema (2026-12-22)
- **Total de vaults no histórico:** 9.482 criados, **3.013 abertos**.
- **Vaults abertos com TVL relevante (`≥ US$ 100 mil`):** apenas **66**.
  - **Metade (33 de 66)** apresentava APR `≤ 0%`.
  - **Mediana de APR** entre os 66: **`+0,9% a.a.`**
  - **HLP oficial (`Hyperliquidity Provider`, TVL US$ 135,5 mi):** APR recente de **`+8,4% a.a.`** (`allPnL` +US$ 141,9 mi).
  - **Acima de `+25% a.a.`:** apenas **22 vaults** (todos esses 22 estavam acima de `+40% a.a.` na janela recente).

**Ressalva crítica sobre o campo `apr`:** a API de vaults da Hyperliquid anualiza os **últimos 30 dias**, o que pode distorcer a leitura quando não cruzado com `allPnL` acumulado e data de criação. Exemplo observado no mesmo snapshot: `alpha-032` (TVL US$ 271 mil) exibia APR de `+212,2%`, mas acumulava prejuízo total de `−US$ 104 mil`. Outros vaults grandes (`Growi HF` US$ 7,7 mi, `DOUBLETOP Vault` US$ 4,2 mi, `BredoStrategy` US$ 2,95 mi) estavam com APR negativo (−8% a −33%).

## Radiografia ao vivo dos 4 maiores vaults independentes no lucro (TVL ≥ US$ 1,5 mi)

| Vault | Criado em | TVL | Fração líder | APR (30d an.) | `allPnL` | Bruto / Líquido | Estratégia observada ao vivo |
|---|---|---:|---:|---:|---:|---:|---|
| `[ Systemic Strategies ] HyperGrowth` (`0xd6e56265…`) | 2025-08-29 | US$ 11,05 mi | 8,3% | +225,6% | +US$ 8,10 mi | `0,68×` / `+0,28×` | 37 posições: `LONG HYPE` (US$ 5,31 mi) contra cesta pulverizada de 36 altcoins em `SHORT` (`MERL`, `W`, `PYTH`, `MORPHO`, `GRASS`, `AERO`, `AVAX`, ~US$ 80–155 mil cada) |
| `Long HYPE & BTC \| Short Garbage` (`0xac26cf5f…`) | 2025-04-09 | US$ 2,73 mi | 59,2% | +156,7% | +US$ 2,85 mi | `1,41×` / `+0,28×` | 40 posições: `LONG HYPE` (US$ 2,09 mi) + `LONG BTC` (US$ 207 mil) contra cesta de 38 altcoins de alto FDV/emissão em `SHORT` (`ETH`, `SOL`, `TRX`, `BNB`, `WLD`, `SUI`…) |
| `+convexity` (`0x5661a070…`) | 2025-08-23 | US$ 1,89 mi | 22,5% | +108,4% | +US$ 530 mil | `0,01×` / `−0,01×` | 99% em caixa (`SHORT BTC` de apenas US$ 22 mil); atua de forma seletiva quando enxerga assimetria |
| `Bitcoin Moving Average Long/Short` (`0xb1505ad1…`) | 2025-10-02 | US$ 1,64 mi | 6,7% | +347,3% | +US$ 512 mil | `1,32×` / `−1,32×` | 1 posição única: `SHORT BTC` (US$ 2,16 mi, +US$ 1,42 mi em aberto), seguindo tendência por média móvel |

## Teste histórico com os vaults fechados incluídos (2026-12-23)
O retrato acima mostra o lado sobrevivente. No [teste do índice curado de vaults](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md) ([D-023](../DECISIONS.md)), os 1.254 vaults com algum tamanho entraram, 623 deles hoje fechados, escolhidos mês a mês sem olhar o futuro. O resultado, de abr/2024 a nov/2026:
- carteiras de *User Vaults* perderam de −25% a −76% a.a. depois das taxas (−14% a −56% pelo método Modified Dietz);
- 100% no HLP rendeu +17% a.a., com queda máxima abaixo de 1%;
- cerca de 6% dos meses de posição foram quebras de −100%, e mais de um terço dos vaults escolhidos estão hoje fechados.

Veredito: PARAR.

## Dá para antecipar a quebra? (2026-12-24)
Teste offline pré-registrado ([D-027](../DECISIONS.md)): **PARAR** ([relatório](../raw/processed/2026-12-24-vaults-sobrevivencia-report.md)); frente encerrada em D-028.
- De jul/2025 em diante, 14,7% dos pares vault-corte com TVL ≥ US$ 100 mil perderam ≥ 50% da cota em 12 semanas.
- Queda, volatilidade, fluxo, pior intervalo, idade e tamanho não batem com folga a regra "queda > 30%": 47,0% contra 44,7% das quebras, com o mesmo número de alertas.
- Quase um terço das quebras parte de vaults a menos de 10% do pico.
- A queda se mede na cota do depositante (Modified Dietz), não em dólares de PnL.

## Leitura estratégica para o Maelstrom
1. **Barra realista de mercado:** no universo de quase 10 mil vaults, a mediana dos vaults com TVL relevante é próxima de zero (`+0,9%`). Uma estratégia auditável entregando `+25%` a `+40% a.a.` com queda controlada já se posiciona no topo do ecossistema — sem necessidade de prometer retornos extremos com alavancagem perigosa.
2. **Alavancagem baixa é regra nos sobreviventes:** todos os quatro maiores vaults independentes positivos operam com alavancagem bruta baixa (`0,01×` a `1,41×`), e nenhum deles é HFT nem copy trading de leaderboard.
3. **Alinhamento estrutural com M1/M2 (Força Relativa e Tendência):** os dois maiores vaults independentes (~US$ 13,8 mi de TVL somados) operam força relativa *long/short* (comprados em líderes e vendidos numa cesta pulverizada de 35–40 altcoins fracas/inflacionárias), enquanto o 4º opera tendência *long/short* em BTC — análogos às hipóteses M2 e M1 em teste fora da amostra ([plano OOS 2023–2026](../plans/2026-12-22-hyperliquid-momentum-oos.md)).
4. **Risco de concentração a evitar:** os dois maiores vaults de força relativa observados estão concentrados manualmente em `LONG HYPE`, expondo-se a risco específico de ativo caso `HYPE` sofra reversão forte. Uma regra sistemática de rotação por força de preço busca evitar casamento fixo com um único ativo — hipótese ainda sujeita à validação *point-in-time* de 2023–2026.

## Fonte
- Consulta direta ao endpoint público `stats-data.hyperliquid.xyz/Mainnet/vaults` e às chamadas `vaultDetails` e `clearinghouseState` em 2026-12-22, registrada a pedido do fundador.

## Páginas relacionadas
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Gestão de Risco](gestao-risco.md)
