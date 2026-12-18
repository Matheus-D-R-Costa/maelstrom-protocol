# Gate 2 Hyperliquid — v2 (bug de ordenação corrigido)

## Veredito v2

**PARAR.** Mesmo protocolo congelado, mesmos dados de fills, após corrigir o bug de ordenação. Top 5 e Top 10 perdem em base (−US$ 13,54, −13,5%) e pessimista (−US$ 23,92), não superam buy-and-hold, mediana aleatória nem o pool (0 de 5 checagens de desempenho). A correção **piorou** o Top 5 em relação à v1 (−7,78): o veredito não depende do bug, mas os números da v1 estavam errados e **não devem ser usados**. Sem capital, chave, ordem, API paga ou bot; D-007/D-009 intactos; resultado positivo, se houvesse, também não liberaria capital.

## O bug e a correção

`perp_fills()` ordenava por `(time, tid)`. Na Hyperliquid o `tid` é pseudo-aleatório, então fills do mesmo milissegundo (uma ordem grande executada em vários fills) eram embaralhados; `position_cycles()` via `startPosition != 0` primeiro e marcava operações reais como `pre=True`, descartadas como sinais.

- Medido nos dados: **559 ciclos `pre=True` excedentes** (mais de 1 por moeda, impossível) nas 41 contas, reproduzindo a auditoria.
- Correção: ordenação estável só por `time` (preserva a ordem da API) e, dentro de cada `(coin, time)`, encadeamento exato `startPosition → after`; se houver ambiguidade (mais de um início possível ou cadeia quebrada), mantém a ordem de entrada. Nenhum parâmetro, filtro, custo, atraso, controle ou data foi alterado.
- Testes: 3 novos testes RED→GREEN (lote no mesmo ms com `tid` fora de ordem e o fill com `startPosition == 0` com o maior `tid`; entrada embaralhada; ambiguidade; contagem de excedentes). Os testes falharam antes da correção e passam agora; suíte completa: 29 testes OK.
- **Sanidade pós-correção:** excedentes caíram de **559 para 30** (−95%), não para 0. O resíduo **não é ordenação**: são saltos reais de `startPosition` sem fill observado (ex.: `HYPE` 385,72 → 2,95), concentrados em ativos HIP-3 `xyz:` e em poucas contas (`0xcbcfb536` 15, `0xe5e096ff` 7, `0x84b91618` 4, `0x8fec806c` 3, `0xaf6f7a06` 1). Esses ciclos ficam `pre=True` (entrada não observável, não copiável) — comportamento correto e conservador. Não investiguei a causa dos fills ausentes (a API pode omitir fills de alguns mercados HIP-3, ou há mudanças de posição fora de fills).

## Reexecução

Mesmas janelas (início 2026-11-18T17:31:50Z, split 2026-12-03T17:31:50Z, fim 2026-12-18T17:31:50Z), mesmos fills (`fills.json.gz` inalterado, sha `e72b1902…`), `MIN_CYCLES=5`, base 15 bps + taker 4,5 bps/lado (39 bps round-trip) + funding real, pessimista, stop −10%, 4 posições, margem US$ 20, controles e 200 sorteios aleatórios (seed igual). Os ciclos recuperados trouxeram **12 ativos ausentes** (BNB, ZK, io:ANTH, kPEPE, xyz:CBRS, CRWV, MSTR, NET, PANW, SOFTBANK, SP500, SPCX), baixados gratuitamente (36 chamadas, 0 erros, 0 429; `market-meta-v2.json`); `market.json.gz` agora os contém (sha `e61c7c20…`; os 47 ativos da v1 permanecem idênticos). Simulador v2 sha-256 `a05ebc09cc58b493fa681a956c250df661a76085e051ee9814301a499f9e057a` (v1: `118386b3…`). Resultados completos em `2026-12-18-hyperliquid-gate2/results-v2.json`; v1 (`results.json` e [relatório v1](2026-12-18-hyperliquid-gate2-report.md)) preservados como histórico corrompido.

## Comparação v1 (corrompida) × v2

| | v1 | v2 |
|---|---:|---:|
| Contas no pool (filtros) | 25 | 25 |
| Elegíveis ao ranking | 5 | 6 |
| Top 5 | `bce1e6`, `e1059d`, `cbcfb5`, `9155ed`, `362a04` | `bce1e6`, `e1059d`, `cbcfb5`, `6daafc`, `9155ed` |
| Top 10 | = Top 5 | = Top 5 + `362a04` (sem sinais) → resultados idênticos |
| Sinais do pool / Top 5 | 207 / 39 | 320 / 76 |
| Sinais `0xe1059d` (3 grandes shorts de BTC incluídos) | 7 | 16 |

Cenário primário (1x, espelhado, banca US$ 100), US$ líquido:

| | v1 | v2 |
|---|---:|---:|
| Top 5 = Top 10, base | −7,78 (32 trades) | **−13,54 (52 trades)** |
| Top 5 = Top 10, pessimista | −14,28 | **−23,92** (49 trades) |
| Pool, base / pessimista | −13,58 / −24,66 | −3,22 / −21,98 |
| Aleatório 5 (mediana), base | −6,00 | −3,93 |
| Aleatório 10 (mediana), base | −9,04 | −4,18 |
| Buy-and-hold BTC / ETH, base | −15,19 / −7,32 | −15,19 / −7,32 (inalterado) |

Detalhes v2 (Top 5, base): drawdown máx. 14,1%; liquidações 0; stops 7; taxa de acerto 27%; taxas US$ 0,94; funding −US$ 0,06; 24 sinais barrados pelo teto de 4 posições. Concentração: 5 traders; um responde por 54% dos trades; 18 ativos, BTC 40% dos trades. PnL por trader para o seguidor: `0x9155ed…` −6,89; `0xcbcfb5…` −5,13; `0x6daafc…` −2,47; `0xbce1e6…` −0,17; **`0xe1059d…` +1,12** (único positivo).

Checagens do critério (v2): Top 5 e Top 10 reprovam em `base>0`, `pess>0`, `>buy-and-hold`, `>mediana aleatória`, `>pool`; só `≥20 trades` passa. Na v1, o Top 5 ainda batia o pool; na v2 não.

Todos os 12 cenários do Top 5/10 seguem negativos (de −9,85 a −48,71). Único cenário positivo: o **pool** com saída de 24 h base 1x (**+US$ 9,19**); não é watchlist congelada nem o cenário primário, e o mesmo pool é −US$ 6,31 no pessimista; não conta para o veredito.

## Nota exploratória post-hoc (fora do veredito)

`sensitivity-posthoc-v2.json`, rodada depois de ver o resultado: com **MIN_CYCLES=2** (7 elegíveis) Top 5 base −6,20 (28 trades), Top 10 −13,54 (52), ambos negativos e abaixo do pool (−3,22). Com **custos zerados no cenário base**: Top 5 −9,68, mas o **pool** fica **+11,78** e a mediana aleatória de 5 +0,70. Ou seja, sem custos o pool amplo seria levemente positivo e o ranking pelos dias 1–15 piora o resultado; nesta amostra, a seleção por PnL/drawdown passado **não** agregou valor fora da amostra. Isso é uma observação de 15 dias e um regime, não evidência de edge do pool (com custos reais ele é negativo).

## Limitações

Iguais às da v1 (15 dias, queda de mercado, poucos traders ativos, viés de leaderboard, candles 15m, funding aproximado, sem execução real), mais: 30 ciclos `pre` residuais por fills ausentes em mercados HIP-3; a v2 foi rodada depois de a v1 ter sido vista (a correção é de bug objetivo, sem mudança de parâmetro, mas não é um novo pré-registro independente).

## Próximo passo

Nenhum autorizado. O critério pré-registrado não foi atingido na v1 nem na v2. Forward shadow gratuito ao vivo só com pedido explícito do fundador.
