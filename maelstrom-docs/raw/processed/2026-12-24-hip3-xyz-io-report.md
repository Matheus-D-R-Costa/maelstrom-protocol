# Relatório: xyz × io com a taxa corrigida (D-030) — MORRE

**Data:** 2026-12-24. **Regra:** [plano](../../plans/2026-12-24-hip3-xyz-io.md), commitado com script e testes antes da conta (`81dabd6`). **Script:** [`hip3_gap.py`](../../../tools/hyperliquid/hip3_gap.py). Zero consultas; v5b e v6 intocadas.

## O io também tem o desconto
Os 7 mercados comuns estão em *growth mode* nos dois criadores: **0,9 bp por lado**, não 9.

## Resultado

| | Custo base (11,0 bps) | Custo otimista (5,8 bps) | Exigido |
|---|---|---|---|
| Operações | 171 | 392 | — |
| Ganho médio líquido por operação | −11,4 bps | −5,6 bps | — |
| IC 95% | −15,6 a −7,1 | −8,0 a −3,0 | acima de zero |
| Retorno sobre o capital | −12,7% a.a. | −14,2% a.a. | ≥ 8% |
| Dólares por ano no tamanho permitido | −US$ 3,7 mil | −US$ 5,4 mil | ≥ US$ 10 mil |

Falha nos três critérios, nos dois custos. **Tese encerrada.** Nenhum dos 5 mercados principais (NVDA, SNDK, MU, META, GOOGL) fica positivo. TSLA fica em +10 bps no custo base, com 3 operações em 48 horas: não informa nada.

## Por que morre
**Antes de qualquer custo, a diferença capturada é ~0** (−0,6 bp por operação na base, 0,0 na otimista). O *funding* soma só 0,2 bp. A diferença vista na vela já sumiu na hora seguinte: é ruído de último negócio em livro raso, ou se fecha em minutos. Taxa zero também não salvaria.

O tamanho também é minúsculo: 10% do volume por hora do io dá de US$ 280 (META) a US$ 48 mil (SNDK).

## Correção feita depois da primeira execução
A primeira rodada mostrou +298% a.a. em SNDK no custo otimista. Era um desdobramento de 8 para 1 em 19/11, que o io ajustou 4 horas antes do xyz, e não lucro. O script passou a ignorar horas com diferença acima de 1.000 bps, com teste. **O veredito já era MORRE antes da correção.** No custo base nada mudou.

## Limites
- Velas de 1 h não mostram diferenças de minutos. Essas existem, mas dependem de velocidade.
- MU, META e GOOGL têm cerca de um mês de dados; o io é novo.
- As operações se agrupam no tempo, então o intervalo real é um pouco mais largo. A média bruta em ~0 não depende disso.

Números completos: [`xyz-io-recheck.json`](2026-12-23-hyperliquid-hip3-probe/xyz-io-recheck.json).
