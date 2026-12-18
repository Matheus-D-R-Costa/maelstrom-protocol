# Auditoria offline de execução e perdas — W02–W08

## Conclusão principal

**O resultado negativo de A0 no portfólio é uma mistura de lacunas reais do simulador com fragilidade da política atual (A0 + saída fixa em 5 min) — e o problema estratégico não desaparece mesmo sob hipóteses otimistas.**

1. **Simulador insuficiente:** os eventos de compra PumpSwap não se comportam de forma uniforme entre tamanhos (`body_bytes`), e há resíduos positivos de taxa além de `lp_fee + protocol_fee` em parcela relevante dos swaps (incluindo mediana de **95 bps** em `buy` 492 B). A aproximação atual de produto constante não valida execução real nesses formatos e tende a **subestimar** custos reais.
2. **Origem das perdas de A0 (`h=300s`):** entre as **222 perdas precificadas**, **185 (83,3%)** já caem no preço bruto e **37 (16,7%)** viram perda por taxas DEX + impacto. Entre as **86 operações `last_known`**, **25 (29,1%)** já tinham queda ≥ 90%, **24** sofreram colapso ≥ 90% da reserva quote e **23** atravessaram `WithdrawEvent` observado.
3. **Sensibilidade à hipótese de −100% nas saídas incertas:** punir `last_known` e `missing_exit` com perda total explica grande parte da magnitude do prejuízo (ex.: D-005 rede zero vai de **−R\$130,31** para **−R\$43,96** usando o último estado observado). **Porém, mesmo removendo todas as saídas incertas (diagnóstico otimista com viés de sobrevivência) e com rede adicional zero, todos os cenários de portfólio ainda terminam negativos (−R\$21,60 a −R\$72,10).**

Nenhuma coleta foi retomada, nenhuma chamada RPC nova foi feita, nenhum capital foi liberado e D-005/D-006 permanecem inalteradas.

---

## 1. Conferência local de execução por formato (`W02–W08`)

Foram auditados **1.547.440 swaps bem-sucedidos** nas sete janelas W02–W08 (hashes verificados contra [scope.json](2026-12-14-accumulation-partial-audit/scope.json)), comparando `quote_amount` e `user_quote_amount` contra a curva de produto constante (`gross_quote`) e verificando identidades de taxas.

| Tipo | `body_bytes` | Eventos | Erro med. vs `quote_amount` | Erro med. vs `user_quote` | `quote == bound` | Resíduo taxa > 0 | Mediana resíduo (bps) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `sell` | 441 | 793.693 | 0,0000% | 0,3009% | 525 | 228.984 | 0,00 |
| `buy` | 504 | 339.005 | 0,2991% | 0,0001% | 339.005 (100%) | 0 (1.322 comp.) | 0,00 |
| `buy` | 489 | 252.033 | 0,0000% | 0,2991% | 479 | 85.380 | 0,00 |
| `buy` | 507 | 128.915 | 7,5756% | 6,6529% | 128.915 (100%) | — (0 comp.) | — |
| `buy` | 492 | 22.824 | 12,4250% | 13,2974% | 0 | 22.271 (97,6%) | **95,00** |
| `buy` | 500 | 10.970 | 7,8285% | 7,6218% | 10.970 (100%) | 0 (2.851 comp.) | 0,00 |

### Achados de execução
- **Campos de compra heterogêneos:** em `buy` 504 B, 507 B e 500 B, `quote_amount` coincide em **100%** dos eventos com `bounded_quote_amount` (o teto/limite informado). Em 504 B, `user_quote_amount` aproxima a curva (`1e-6`), enquanto em 507 B, 492 B e 500 B o erro mediano permanece em **6,6%–13,3%**. A fórmula aproximada atual **não está validada** para esses formatos.
- **Taxas além de `lp_fee + protocol_fee`:** há resíduo positivo não explicado em **28,8%** dos `sell` 441 B, **33,9%** dos `buy` 489 B e **97,6%** dos `buy` 492 B (mediana de 95 bps), compatível com taxas de criador ou deduções não incorporadas no harness atual.

---

## 2. Decomposição das perdas de A0 (`h=300s`, 681 sinais)

Distribuição geral: **364 `priced_nonloss`** (mediana +8,44%, média +19,33%), **222 `priced_loss`** (mediana −5,61%, média −16,66%), **86 `last_known`**, **5 `missing_entry`** e **4 `missing_exit`**.

### Perdas precificadas (`222` operações)
- **Queda de preço bruto (`gross_return < 0`):** **185** operações (83,3%).
- **Viraram perda por fricção DEX + impacto (`gross >= 0`, `net < 0`):** **37** operações (16,7%).
- **Arrasto de taxa + impacto (`gross − net`):** mediana **0,63%** nas perdas (**0,71%** em todas as 586 precificadas; média **1,05%**).
- **Severidade:** **86** perdas ≤ −10% e **20** perdas ≤ −50% (as piores atingem −99,99%, com reservas quote drenadas para 2–218 lamports).
- **Retirada de liquidez e colapso:** **5** perdas atravessam `WithdrawEvent` observado (contra 2 nas 364 não-perdas) e **9** apresentam queda ≥ 90% da reserva quote.

### Saídas incertas (`86` operações `last_known`)
- Mediana no último estado observado: **−1,51%**; média: **−26,58%**.
- **53/86 (61,6%)** já estavam negativas; **27/86 (31,4%)** ≤ −50%; **25/86 (29,1%)** ≤ −90%.
- **23/86 (26,7%)** atravessaram `WithdrawEvent` observado e **24/86 (27,9%)** tiveram queda ≥ 90% da reserva quote.
- Conclusão: `last_known` concentra grande parte dos eventos de dreno/retirada de liquidez; descartá-las gera forte viés de sobrevivência.

---

## 3. Sensibilidade do portfólio cronológico às saídas incertas

Replay cronológico W02–W08 (banca R\$500, posição R\$50, Kmax 3, câmbio hipotético R\$900/SOL), comparando o estresse conservador (−100% em `last_known` e `missing_exit`) com dois diagnósticos de sensibilidade:

| Modo de tratamento das saídas incertas | Rede/ciclo | Política | Aceitas | Saldo final | Resultado | Drawdown máx. | Hard kill |
|---|---:|---|---:|---:|---:|---:|---|
| Estresse −100% (`last_known` e `missing_exit`) | R\$0,00 | D-005 | 24 | R\$369,69 | **−R\$130,31** | R\$203,61 | Sim |
| Estresse −100% (`last_known` e `missing_exit`) | R\$0,00 | Candidato | 19 | R\$426,02 | **−R\$73,98** | R\$159,32 | Não |
| Estresse −100% (`last_known` e `missing_exit`) | R\$1,80 | D-005 | 20 | R\$388,25 | **−R\$111,75** | R\$174,05 | Sim |
| Estresse −100% (`last_known` e `missing_exit`) | R\$1,80 | Candidato | 11 | R\$450,65 | **−R\$49,35** | R\$67,36 | Não |
| `last_known` observado (`missing_exit` −100%) | R\$0,00 | D-005 | 34 | R\$456,04 | **−R\$43,96** | R\$117,28 | Não |
| `last_known` observado (`missing_exit` −100%) | R\$0,00 | Candidato | 27 | R\$471,97 | **−R\$28,03** | R\$120,83 | Não |
| `last_known` observado (`missing_exit` −100%) | R\$1,80 | D-005 | 22 | R\$440,99 | **−R\$59,01** | R\$125,96 | Não |
| `last_known` observado (`missing_exit` −100%) | R\$1,80 | Candidato | 11 | R\$450,65 | **−R\$49,35** | R\$67,36 | Não |
| Somente `priced` *(diagnóstico c/ viés de sobrevivência)* | R\$0,00 | D-005 | 39 | R\$467,13 | **−R\$32,87** | R\$110,15 | Não |
| Somente `priced` *(diagnóstico c/ viés de sobrevivência)* | R\$0,00 | Candidato | 33 | R\$478,40 | **−R\$21,60** | R\$110,30 | Não |
| Somente `priced` *(diagnóstico c/ viés de sobrevivência)* | R\$1,80 | D-005 | 30 | R\$461,67 | **−R\$38,33** | R\$105,28 | Não |
| Somente `priced` *(diagnóstico c/ viés de sobrevivência)* | R\$1,80 | Candidato | 15 | R\$427,90 | **−R\$72,10** | R\$90,11 | Não |

---

## 4. Limitações e próximos critérios

### Limitações mantidas
- Comparação contra campos do mesmo evento não equivale a validação independente contra instruções/saldos reais de transação (`pre/postTokenBalances`); vaults reais só foram verificados em 3 compras de outra amostra.
- O diagnóstico `priced_only_survivorship_diagnostic` exclui saídas incertas e **não é executável**; serve apenas para mostrar que o prejuízo não é mero artefato do estresse de −100%.
- A causa econômica de cada queda (dump do alvo, venda de terceiros, rug ou mudança de regime) não é provada apenas pela trajetória de reservas.

### Próximos critérios sugeridos (uma hipótese por vez, sem capital)
1. **Antes de qualquer otimização:** validar o layout/arredondamento e taxas (incluindo taxa de criador) dos formatos `buy` 492/500/504/507 B e `sell` 441 B contra transações reais já disponíveis ou amostra pequena autorizada.
2. **Estudo de trajetórias (Frente 2):** inspecionar offline nas 681 operações de A0 se os trades chegaram a abrir margem positiva relevante antes de cair (MFE/MAE) — para saber se uma política de saída diferente (ex.: trailing ou saída por deterioração de liquidez) faz sentido ser testada em nova amostra futura, ou se a maioria das perdas já nasce ruim.
3. **Sem capital e sem ajustar parâmetros na mesma amostra:** qualquer regra de saída ou seleção derivada desta auditoria exigirá validação fora da amostra em dados novos.

---

## Reprodução e artefatos

- Executor: `tools/p0_pumpswap/execution_audit.py`
- Testes: `tools/p0_pumpswap/test_execution_audit.py`
- Artefatos preservados: [v1](2026-12-14-execution-loss-audit.json) · [v2](2026-12-14-execution-loss-audit-v2.json) · [v3 (completo)](2026-12-14-execution-loss-audit-v3.json)
- Relatório parcial base: [análise parcial W02–W08](2026-12-14-accumulation-partial-audit.md)

```bash
python3 -B -m tools.p0_pumpswap.execution_audit \
  --out maelstrom-docs/raw/processed/2026-12-14-execution-loss-audit-v3.json
```
