# Janela Técnica de Acumulação — 2026-12-09

> **Corrigenda:** a tabela financeira abaixo é histórica e foi afetada por bugs de orientação/unidades. Os +4,35% não são evidência válida. Consulte a [correção e o recálculo v2](2026-12-09-corrigenda-analise-acumulacao.md). O coletor registrou zero no seu indicador de gap; isso não prova cobertura integral.

## Objetivo

Validar o coletor de janelas longas com reconexão e medir se o endpoint público sustenta 15 min sem lacuna material. **Não é avaliação da tese.**

## Coleta

- Duração: 900 s; 1 segmento conectado; 0 gaps; `gap_fraction=0`.
- **140.907 registros**, **41,7 MB gzip**; 1.380 pools; sem truncamento.
- Metadados: 1.380 pools, 14 chamadas `getMultipleAccounts`, zero erro.
- Eventos: 67.402 Buy, 68.211 Sell, além de 18 Withdraw, 20 CreatePool e eventos auxiliares.

O gate técnico passou: sem desconexão e sem gap acima do teto.

## Leitura preliminar

Com warmup 5 min, acumulação 2 min, entrada `slot+1`, dedup por pool, custo efetivo real dos eventos e impacto de 0,1 SOL:

| Horizonte | Classe | Sinais | Saídas | Mediana líquida | Média aparada | `missing` |
|---|---|---:|---:|---:|---:|---:|
| 5 min | B0 | 51 | 50 | +4,77% | +0,53% | 0 |
| 5 min | B1 | 49 | 49 | +4,23% | +0,15% | 0 |
| 5 min | A0 | 26 | 25 | +4,35% | +5,62% | 1 |
| 5 min | FLOW | 51 | 49 | +4,40% | +2,45% | 1 |
| 1 min | B0 | 411 | 405 | +0,068% | +0,78% | 3 |
| 1 min | B1 | 329 | 328 | −0,012% | +0,04% | 1 |
| 1 min | A0 | 98 | 97 | +0,092% | +0,71% | 1 |
| 1 min | FLOW | 390 | 385 | +0,036% | +0,45% | 4 |

- Taxa round-trip mediana nos eventos analisados: **60 bps**.
- A0 **não supera B0** na mediana de 5 min; a média aparada é maior, mas a amostra é de uma única janela e 25 saídas.
- Em 1 min, A0 tem mediana levemente superior a B0, também sem significância.
- O resultado de 5 min é grande demais para ser tratado como edge sem as 12 janelas independentes; pode ser movimento agregado do mercado.

## Conclusão

O coletor está tecnicamente apto e a campanha de 12 janelas foi agendada. A janela técnica **não autoriza conclusão sobre A0** e não deve ser usada para escolher horizonte ou parâmetros.

Artefatos: [eventos](2026-12-09-accumulation-technical/technical-15m-events.jsonl.gz), [resultado técnico](2026-12-09-accumulation-technical/technical-15m-result.json), [metadados](2026-12-09-accumulation-technical/pool-metadata.json) e [harness 5 min](2026-12-09-accumulation-technical/technical-15m-h300.json), [1 min](2026-12-09-accumulation-technical/technical-15m-h60.json).

## Limites

- Uma janela não representa dias/regimes.
- O endpoint público passou uma vez; a campanha ainda pode falhar.
- O impacto é determinístico, não execução real.
- `last_known_exit` e `missing` foram reportados; não foram descartados silenciosamente.
