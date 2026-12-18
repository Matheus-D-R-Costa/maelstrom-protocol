# Auditoria corretiva do Harness — 2026-12-08

## Origem

Execução offline do harness corrigido sobre os dados já existentes, sem novas chamadas de rede. O objetivo é diagnóstico de engenharia, não avaliação de rentabilidade.

## Correções aplicadas

- custo `fee_bps_round_trip` agora é subtraído **uma vez**;
- entrada exige `entry.slot >= signal.slot + 1`;
- sinais são deduplicados por pool durante o horizonte;
- sinais que não caberiam no horizonte antes do fim da janela são excluídos de forma explícita;
- retornos com `|retorno| > 5` são isolados como outlier;
- suporte opcional a metadados de pool para normalizar `base_mint`/`quote_mint`.

A normalização por metadados **não foi aplicada** nesta auditoria porque a coleta em massa de contas de pool foi deliberadamente evitada para não abusar de chamadas de rede. Portanto, estes números ainda podem conter pools invertidas e não são a conclusão final.

## B1b após as correções

| Janela | 0 bps mediana | 100 bps mediana | 0 bps média aparada | 100 bps média aparada |
|---|---:|---:|---:|---:|
| A6 | +0,0032% | −0,9968% | +0,0068% | −0,9932% |
| W1 | +0,0037% | −0,9963% | +1,3660% | +0,3660% |
| W2 | +0,0035% | −0,9965% | −0,3090% | −1,3090% |
| W3 | +0,0026% | −0,9974% | −4,3382% | −5,3382% |

- B1b continua com mediana bruta minúscula e **negativa em 100 bps em todas as janelas**.
- W1 tem média/aparada positivas apenas por causa de cauda; a mediana é ~zero.
- W3 mantém cauda negativa relevante e o outlier extremo anterior deixa de dominar a média após a nova seleção de entrada.
- A deduplicação e a exigência de slot seguinte reduziram drasticamente o número de sinais; os detalhes estão nos JSONs.

## Consequência

A conclusão qualitativa anterior — “B1b não demonstrou vantagem econômica e não sobrevive a custos” — permanece. Mas os valores antigos de “100 bps” estavam incorretos (cobravam 200 bps) e os sinais sobrepostos inflavam a amostra.

Ainda faltam:

- normalização de orientação por metadados de pool;
- modelo real de taxas, impacto e rede;
- tratamento de pool silenciosa/drenada;
- decisão sobre horizonte de minutos para a tese de acumulação.

## Artefatos

Resultados em [2026-12-08-corrected-audit](2026-12-08-corrected-audit/).

Nenhuma conclusão de rentabilidade ou autorização de capital é derivada desta auditoria.
