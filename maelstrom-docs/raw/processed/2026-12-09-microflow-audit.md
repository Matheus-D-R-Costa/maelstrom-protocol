# Auditoria final do micro-fluxo B1b — 2026-12-09

## Escopo

Análise offline das 12 janelas de 60 s coletadas em 2026-12-08/09, com o harness corrigido e orientação de pool normalizada por metadados. Não houve capital, transação ou otimização de parâmetros.

## Dados

- **12/12 janelas concluídas**, sem falha de coleta.
- **142.685 registros** de eventos; **1.942 pools únicas**.
- Metadados: **1.942 pools consultadas**, 20 chamadas `getMultipleAccounts`, zero erro.
- Orientação: **437** pools com base WSOL (evento invertido), **1.178** canônicas, **321** sem par suportado e **6** com dois lados suportados; 327 pools excluídas da leitura canônica.
- Tempo: warmup 30 s, horizonte 10 s, acumulação 15 s; entrada no slot seguinte; deduplicação por pool; borda e outlier tratados.

Artefatos: [manifesto da campanha](2026-12-08-microflow-campaign/manifest.json), [metadados](2026-12-08-microflow-campaign/pool-metadata.json), [resumo](2026-12-09-microflow-audit/summary.json) e [resultados por janela](2026-12-09-microflow-audit/).

## Resultado B1b por janela

| Janela | Sinais | Saídas | 0 bps | 25 bps | 100 bps | missing |
|---|---:|---:|---:|---:|---:|---:|
| w01 | 32 | 24 | +0,0023% | −0,2477% | −0,9977% | 8 |
| w02 | 45 | 37 | +0,1228% | −0,1272% | −0,8772% | 8 |
| w03 | 33 | 23 | +0,1074% | −0,1426% | −0,8926% | 10 |
| w04 | 33 | 22 | +0,0492% | −0,2008% | −0,9508% | 11 |
| w05 | 30 | 14 | +0,2503% | +0,0003% | −0,7497% | 16 |
| w06 | 40 | 21 | +0,0481% | −0,2019% | −0,9519% | 19 |
| w07 | 31 | 23 | +0,0593% | −0,1907% | −0,9407% | 8 |
| w08 | 31 | 27 | +0,0519% | −0,1981% | −0,9481% | 4 |
| w09 | 34 | 26 | +0,1037% | −0,1463% | −0,8963% | 8 |
| w10 | 31 | 25 | +0,3594% | +0,1094% | −0,6406% | 6 |
| w11 | 29 | 25 | +0,1617% | −0,0883% | −0,8383% | 4 |
| w12 | 22 | 11 | +0,0060% | −0,2440% | −0,9940% | 11 |

## Agregado

| Custo | Medianas positivas | Mediana das medianas | Média das medianas |
|---|---:|---:|---:|
| 0 bps | 12/12 | **+0,0815%** | +0,1102% |
| 25 bps | 2/12 | **−0,1685%** | −0,1398% |
| 50 bps | 0/12 | **−0,4185%** | −0,3898% |
| 100 bps | 0/12 | **−0,9185%** | −0,8898% |

- B1b total: **391 sinais, 278 saídas, 113 `missing_forward` (28,9%)**.
- B0 e B1 também têm medianas brutas positivas e minúsculas; a 25 bps ficam em −0,165% e −0,176%. **B1b não supera os baselines.**
- A 100 bps, todas as classes ficam negativas em 12/12 janelas.
- O outlier extremo anterior não domina mais; o problema é estrutural: o ganho bruto é próximo de zero e menor que o custo.

## Interpretação

Sob as definições atuais, **B1b de micro-fluxo não é uma estratégia viável**. O sinal bruto existe, mas é pequeno demais para pagar taxas, impacto e rede; a 25 bps a mediana já é negativa. Não há base para shadow mode, otimização de thresholds ou capital real.

O resultado não prova que toda forma de acumulação falha. Ele rejeita especificamente **entrada e saída em 10 s com acumulação de 15 s**. A tese original de acumulação em horizonte maior continua não testada.

## Limitações

- O custo de 25 bps é ilustrativo. Nos eventos de 2026-12-09, a mediana de `lp_fee + protocol_fee` foi **~30 bps por lado / ~60 bps round trip**, então os cenários de 25 bps round trip eram otimistas; a conclusão negativa não muda.
- A taxa efetiva ainda precisa ser confirmada por pool/evento e incluir eventual taxa de criador ausente no evento.
- Não há modelo de impacto, prioridade, slippage ou falha de execução.
- Metadados foram coletados após as janelas; mints de pool são imutáveis, mas a fotografia não é point-in-time de cada bloco.
- Pools sem par WSOL/USDC foram excluídas da leitura canônica.
- `missing_forward` de 28,9% é material e reduz a amostra efetiva.
- Janelas de 60 s não testam acumulação de minutos.

## Conclusão operacional

1. Encerrar o ramo **micro-fluxo B1b** como desfavorável.
2. Não ajustar parâmetros nos mesmos dados para tentar ressuscitá-lo.
3. Não autorizar capital, shadow ou coleta contínua com base neste resultado.
4. Se o produto continuar, testar uma tese diferente — horizonte de acumulação maior ou outro sinal — com protocolo e coleta próprios.
