# Diagnóstico de trajetórias intraposição (MFE/MAE) — A0 em W02–W08

## Conclusão principal

**As operações A0 abrem margem favorável relevante antes dos 5 minutos, mas nenhuma regra simples de saída vista isoladamente resolve o problema sem trade-offs severos — e o diagnóstico expõe um problema de seleção de carteiras.**

1. **Margem intraposição vs. devolução:** nas **672 operações A0 com entrada e saída** (`586 priced + 86 last_known`), o MFE mediano é **+6,60%** (média **+19,15%**) contra retorno final mediano de **+1,71%** (devolução mediana de **3,45 p.p.**, média **17,58 p.p.**). Porém, entre as **222 perdas precificadas**, **37,4% (83/222) nunca ficaram positivas** (`MFE ≤ 0`) e o MFE mediano das perdas é baixo (**+0,72%**).
2. **Trade-off de stop curto:** nas **364 vencedoras**, o pior momento (`MAE`, mediana **−2,13%**, p10 **−13,13%**) ocorre muito cedo (**13,5 s** medianos), enquanto o pico (`MFE`, mediana **+12,19%**) ocorre perto do fim da janela (**280,6 s**). Stops apertados logo após a entrada tendem a cortar vencedoras no ruído inicial.
3. **Sair na primeira venda do alvo (`P1` ingênuo) corta vencedoras:** a carteira-alvo vendeu dentro dos 5 min em **57,9% (389/672)** das operações — com mediana em apenas **36,9 s** (**67,3%** das vencedoras tiveram venda do alvo, em **31,4 s** medianos). Sair no próximo slot após a primeira venda melhora **79/112** das perdas precificadas e **19/30** das `last_known`, mas derruba as vencedoras de **+8,44%** para **+0,10%** medianos (retorno agregado mediano no próximo slot: **−0,54%**). Isso aponta que a seleção atual por atividade no warmup inclui muitos traders/bots de giro curtíssimo.
4. **Sair após queda ≥ 30% da reserva quote chega tarde demais:** dispara em **63/672** operações, mas no próximo slot o retorno executável mediano já está em **−83,94%** (**−99,97%** nas `last_known`). Drenos/retiradas bruscas ocorrem em um ou poucos slots, antes que uma reação off-chain consiga escapar.

**Escopo e cautela:** este é um diagnóstico retrospectivo sobre `W02–W08`, sem novas chamadas RPC, sem retomada de coleta e sem liberação de capital. Observar MFE retrospectivo não prova que uma regra online consiga capturá-lo; qualquer política de saída ou filtro motivado por este achado exige validação fora da amostra em dados novos.

---

## 1. Resumo de MFE, MAE e devolução por grupo (`q = 0,1 SOL`, `h = 300 s`)

| Grupo | Ops | Final med. | MFE med. | MAE med. | Devolução med. (média) | Tempo até MFE med. | Tempo até MAE med. | `MFE ≤ 0` | `MFE ≥ +5%` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Todas (`all_matched`) | 672 | +1,71% | +6,60% | −3,30% | 3,45 p.p. (17,58) | 213,7 s | 54,1 s | 107 (15,9%) | 389 (57,9%) |
| Precificadas (`all_priced`) | 586 | +2,11% | +7,48% | −3,18% | 3,51 p.p. (13,92) | 234,8 s | 54,9 s | 83 (14,2%) | 356 (60,8%) |
| Perdas (`priced_loss`) | 222 | −5,61% | +0,72% | −9,88% | 9,61 p.p. (22,41) | 81,5 s | 209,9 s | **83 (37,4%)** | 66 (29,7%) |
| Não-perdas (`priced_nonloss`) | 364 | +8,44% | +12,19% | −2,13% | 2,73 p.p. (8,74) | 280,6 s | 13,5 s | 0 (0,0%) | 290 (79,7%) |
| Incertas (`last_known`) | 86 | −1,51% | +2,92% | −5,82% | 3,04 p.p. (42,53) | 84,4 s | 52,9 s | 24 (27,9%) | 33 (38,4%) |

*Nove sinais de A0 sem entrada/saída (`5 missing_entry`, `4 missing_exit`) ficaram fora das 672 trajetórias.*

### Distribuição de MFE nas perdas (`222` `priced_loss`) e incertas (`86` `last_known`)
- **`priced_loss` (222):** 83 nunca ficam positivas (`MFE ≤ 0`); 139 passam de 0%; 105 passam de +1%; 93 passam de +2%; 66 passam de +5%; 43 passam de +10%. Em **168/222 (75,7%)**, o pico ocorre antes do fundo (`MFE` em 81,5 s vs. `MAE` em 209,9 s).
- **`last_known` (86):** 24 nunca ficam positivas; 62 passam de 0%; 51 passam de +2%; 33 passam de +5%; 18 passam de +10%. O p75 da devolução é **100,5 p.p.**, refletindo tokens que sobem inicialmente e depois sofrem dreno total de liquidez.

---

## 2. Diagnóstico de gatilhos reativos (próximo slot após o evento)

### A. Primeira venda da carteira-alvo na mesma pool
| Grupo | Alvo vendeu | Tempo med. 1ª venda | Com próximo slot | Retorno med. no próximo slot | Retorno médio no próximo slot | Melhorou vs. saída em 5 min |
|---|---:|---:|---:|---:|---:|---:|
| Todas (`all_matched`, 672) | 389 (57,9%) | 36,9 s | 386 | **−0,54%** | +0,39% | 117 / 386 |
| Perdas (`priced_loss`, 222) | 113 (50,9%) | 65,3 s | 112 | −1,40% | −5,07% | 79 / 112 |
| Não-perdas (`priced_nonloss`, 364) | **245 (67,3%)** | **31,4 s** | 244 | **+0,10%** | +3,87% | 19 / 244 |
| Incertas (`last_known`, 86) | 31 (36,0%) | 6,1 s | 30 | −0,74% | −7,60% | 19 / 30 |

### B. Queda ≥ 30% da reserva quote em relação à entrada
| Grupo | Disparou | Tempo med. disparo | Com próximo slot | Retorno med. no próximo slot | Retorno médio no próximo slot | Melhorou vs. saída em 5 min |
|---|---:|---:|---:|---:|---:|---:|
| Todas (`all_matched`, 672) | 63 (9,4%) | 108,3 s | 58 | **−83,94%** | −75,74% | 29 / 58 |
| Perdas (`priced_loss`, 222) | 33 (14,9%) | 197,1 s | 31 | −52,31% | −64,59% | 18 / 31 |
| Não-perdas (`priced_nonloss`, 364) | 2 (0,5%) | 200,5 s | 2 | −25,27% | −25,27% | 0 / 2 |
| Incertas (`last_known`, 86) | 28 (32,6%) | 57,0 s | 25 | **−99,97%** | −93,60% | 11 / 25 |

---

## 3. Estabilidade por janela (`W02–W08`)

| Janela | Ops | MFE med. (`all_matched`) | MAE med. (`all_matched`) | Devolução med. | MFE med. (`priced_loss`) |
|---|---:|---:|---:|---:|---:|
| W02 | 74 | +7,73% | −3,20% | 4,11 p.p. | +1,21% |
| W03 | 90 | +8,99% | −3,68% | 3,69 p.p. | +2,33% |
| W04 | 86 | +5,47% | −2,08% | 2,50 p.p. | +0,79% |
| W05 | 103 | +5,00% | −4,49% | 4,19 p.p. | +1,13% |
| W06 | 101 | +5,85% | −4,84% | 6,07 p.p. | +0,51% |
| W07 | 83 | +9,23% | −3,29% | 2,82 p.p. | +1,09% |
| W08 | 135 | +7,24% | −2,51% | 3,06 p.p. | +0,01% |

---

## 4. Interpretação e próximo passo natural

- **Sobre saídas (Frente 2):**
  - *Trailing* após ganho relevante (ex.: ativação depois de um ganho mínimo, sem stop inicial apertado) continua sendo hipótese plausível para capturar parte da devolução de `priced_loss`/`last_known` sem cortar vencedoras nos primeiros 15 s — mas **não** pode ser calibrado nesta mesma amostra e declarado validado.
  - Reagir a queda de liquidez de 30% **não salva** contra drenos em um único slot.
  - Sair na primeira venda do alvo (`P1` simples) **não funciona** com a seleção atual de carteiras, porque mais de dois terços das vencedoras têm venda do alvo em ~31 s.
- **Conexão direta com a Frente 3 (seleção de carteiras / grafo):**
  - O fato de a carteira-alvo vender em mediana de **36,9 s** (e **6,1 s** nas `last_known`) sugere investigar offline **quais perfis de carteira estão gerando os sinais A0** (bots de giro ultracurto, flips imediatos, concentração em carteiras/pools específicas) antes de construir qualquer indexador completo de grafo.

---

## Limitações e reprodução

- MFE/MAE são diagnósticos retrospectivos; não representam lucro capturável.
- Retornos intraposição usam o mesmo modelo de curva e taxas do harness, cujas lacunas de formato/resíduo de taxa estão documentadas em [auditoria de execução](2026-12-14-execution-loss-audit.md).
- Não há custo adicional de rede/tip, falhas de envio ou reação adversarial.
- Executor: `tools/p0_pumpswap/trajectory_audit.py` · Testes: `tools/p0_pumpswap/test_trajectory_audit.py` · Dados completos: [2026-12-14-trajectory-audit.json](2026-12-14-trajectory-audit.json).

```bash
python3 -B -m tools.p0_pumpswap.trajectory_audit \
  --out maelstrom-docs/raw/processed/2026-12-14-trajectory-audit.json
```
