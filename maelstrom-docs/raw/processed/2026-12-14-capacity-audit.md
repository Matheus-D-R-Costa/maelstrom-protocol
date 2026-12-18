# Auditoria de capacidade econômica (Frente 4) e síntese integrada das 4 frentes — W02–W08

## Conclusão principal

**A configuração atual do Maelstrom (A0 + saída fixa em 5 min) está presa em uma pinça dupla de viabilidade econômica — e aumentar capital não resolve o problema:**

1. **Na ponta de baixo (banca D-005: R$500 / posição R$50):** o impacto na pool é baixo (99,0% dos sinais cabem em ≤1% da reserva quote; arrasto DEX+impacto mediano de **0,66%**), **mas custos fixos de rede e OPEX esmagam a banca**. Um custo de rede/tip de R$1,80 por ciclo já consome **3,60% por operação** (mais que toda a mediana modelada de A0). Em OPEX mensal, até uma VPS de **R$100/mês** exige **+20%/mês líquidos só para empatar**, e um stream pago de **R$600/mês** exige **+120%/mês**. Em R$500 de banca, qualquer infraestrutura paga é matematicamente inviável.
2. **Na ponta de cima (escalar banca para diluir OPEX):** o *price impact* fecha o teto muito cedo. Com posição de **R$1.500** (~1,67 SOL; banca R$15.000), a cobertura de profundidade cai para **55,7%**, o arrasto mediano sobe para **2,25%** e a **mediana geral de A0 vira negativa (−0,21%)**. Com posição de **R$5.000** (~5,56 SOL; banca R$50.000), apenas **13,7%** cabem em ≤1% da reserva, o arrasto explode para **5,80%** e a mediana cai para **−3,01%**.
3. **Replay cronológico em todas as escalas (`60` cenários: 5 bancas × 2 modos de incerteza × 3 custos de rede × 2 políticas):** **0 de 60 cenários terminaram positivos.** Aumentar o capital de R$500 para R$50.000 apenas aumenta a perda absoluta em reais (ex.: D-005 estresse 100%, rede zero vai de **−R$130,31** para **−R$4.561,13**).

Nenhuma chamada RPC foi feita, nenhuma coleta foi retomada, nenhum capital foi liberado e D-005/D-006 permanecem inalteradas.

---

## 1. Break-even mensal de OPEX por tamanho de banca

Retorno mensal líquido sobre a banca exigido **apenas para pagar a infraestrutura** (antes de qualquer lucro real ou remuneração do tempo de engenharia):

| Banca (D-005 10×) | Posição (10%) | OPEX R$0 (OCI free) | OPEX R$100/mês (VPS) | OPEX R$600/mês (~US$110) | OPEX R$2.750/mês (~US$500) |
|---:|---:|---:|---:|---:|---:|
| R$500 | R$50 | 0,0% | **20,0%/mês** | **120,0%/mês** | **550,0%/mês** |
| R$1.500 | R$150 | 0,0% | 6,7%/mês | 40,0%/mês | 183,3%/mês |
| R$5.000 | R$500 | 0,0% | 2,0%/mês | 12,0%/mês | 55,0%/mês |
| R$15.000 | R$1.500 | 0,0% | 0,7%/mês | 4,0%/mês | 18,3%/mês |
| R$50.000 | R$5.000 | 0,0% | 0,2%/mês | 1,2%/mês | 5,5%/mês |

---

## 2. Curva de capacidade e impacto por tamanho de posição (`W02–W08`, `672` ops A0)

Hipótese de câmbio: **R$900/SOL** (apenas referência paramétrica, não cotação medida). Estresse `+95 bps` representa o resíduo mediano de taxa não modelada encontrado em `buy` 492 B na [Frente 1](2026-12-14-execution-loss-audit.md).

| Posição (R$) | Notional (SOL) | Profundidade ≤1% | Arrasto med. DEX+impacto | Mediana geral | Mediana `priced` | `priced` +95 bps | Rede R$0,02 (%) | Rede R$1,80 (%) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R$50 | 0,056 | 99,0% (665) | 0,66% | +1,77% | +2,15% | +1,18% | 0,04% | **3,60%** |
| R$150 | 0,167 | 97,6% (656) | 0,78% | +1,59% | +2,05% | +1,08% | 0,01% | 1,20% |
| R$500 | 0,556 | 86,5% (581) | 1,17% | +0,99% | +1,74% | +0,78% | 0,004% | 0,36% |
| R$1.500 | 1,667 | **55,7%** (374) | **2,25%** | **−0,21%** | +0,62% | **−0,33%** | 0,001% | 0,12% |
| R$5.000 | 5,556 | **13,7%** (92) | **5,80%** | **−3,01%** | **−1,87%** | **−2,80%** | 0,0004% | 0,04% |

- **Frequência observada:** 681 sinais A0 em 105 minutos efetivos pós-warmup (~6,5 sinais/min). Sob `Kmax = 3` e `h = 5 min`, o teto teórico de giro é 36 ops/hora; no replay cronológico de W02–W08, a fila aceitou entre **9 e 43 operações** (a maioria barrada por `Kmax`, pausa diária, reserva ou — em tamanhos maiores — profundidade).

---

## 3. Replay cronológico em escalas proporcionais a D-005 (0/60 positivos)

Abaixo um recorte representativo (rede R$0,00 e R$1,80; tabela completa com R$0,02 e política candidata em [2026-12-14-capacity-audit.json](2026-12-14-capacity-audit.json)):

| Banca / Posição | Modo de saídas incertas | Rede/ciclo | Política | Aceitas (barradas prof.) | Resultado (R$) | Resultado (%) | Hard kill |
|---|---|---:|---|---:|---:|---:|---|
| R$500 / R$50 | Estresse −100% | R$0,00 | D-005 | 24 (0) | **−R$130,31** | −26,1% | Sim |
| R$500 / R$50 | `last_known` observado | R$0,00 | D-005 | 34 (0) | **−R$43,96** | −8,8% | Não |
| R$1.500 / R$150 | Estresse −100% | R$0,00 | D-005 | 21 (1) | **−R$312,10** | −20,8% | Sim |
| R$5.000 / R$500 | Estresse −100% | R$0,00 | D-005 | 15 (2) | **−R$918,84** | −18,4% | Não |
| R$5.000 / R$500 | `last_known` observado | R$1,80 | D-005 | 38 (6) | **−R$408,78** | −8,2% | Não |
| R$15.000 / R$1.500 | Estresse −100% | R$0,00 | D-005 | 9 (13) | **−R$3.053,34** | −20,4% | Sim |
| R$50.000 / R$5.000 | Estresse −100% | R$0,00 | D-005 | 28 (200) | **−R$4.561,13** | −9,1% | Não |

---

## 4. Síntese integrada das 4 frentes de auditoria (2026-12-14)

| Frente | Pergunta respondida | Veredito nos dados W02–W08 | Relatório |
|---|---|---|---|
| **1 — Execução e perdas** | Simulador ruim ou estratégia ruim? | **Ambos.** Formatos `buy` 504/507/492/500 B não são uniformes e há resíduos de taxa não modelados (até 95 bps em 492 B). Mas mesmo zerando rede e removendo todas as saídas incertas (`priced_only`), o portfólio A0 ainda fecha negativo (−R$21,60 a −R$72,10). | [Execução e perdas](2026-12-14-execution-loss-audit.md) |
| **2 — Trajetórias MFE/MAE** | Outra saída resolveria sozinha? | **Não de forma simples.** 37,4% das perdas nunca ficam positivas; stop inicial curto corta vencedoras (MAE mediano −2,13% em 13,5 s vs. MFE +12,19% em 280,6 s); sair na 1ª venda do alvo derruba vencedoras (+8,44% → +0,10%); sair após queda ≥30% de liquidez chega tarde (−83,94% no próximo slot). | [Trajetórias MFE/MAE](2026-12-14-trajectory-audit.md) |
| **3 — Carteiras e pools** | Onde se concentram as perdas? | **Dois mecanismos distintos:** (a) *spray bots* multi-pool poluem ~1/3 dos sinais com retorno negativo (top 10 carteiras = 24,9% dos sinais); (b) pools `< 50 SOL` (30,4% `last_known`, mediana −3,27%) e pools `< 20 min` (42,6% das perdas severas) em carteiras descartáveis de 1 uso (47 rugs em 46 carteiras; 0 criadores diretos). | [Perfis de carteira](2026-12-14-wallet-profile-audit.md) |
| **4 — Capacidade e OPEX** | Existe tamanho viável hoje? | **Não na configuração atual (0/60 cenários positivos).** Banca de R$500 não aguenta OPEX pago nem priority fee alto; acima de R$1.500/trade o impacto destrói a mediana. Uma eventual janela estreita existiria apenas perto de R$5.000 de banca + OPEX ≤ R$100/mês **se** um sinal corrigido provar edge positivo fora da amostra. | Este documento |

### Opções de decisão para o fundador (sem ação automática)
1. **Encerrar ou congelar o ramo atual de copy trading em PumpSwap com banca de R$500:** decisão racional diante da pinça OPEX/capacidade + 0/60 cenários positivos + lacunas de execução ainda abertas.
2. **Testar uma única hipótese limpa fora da amostra (sem otimizar em W02–W08):** antes de qualquer coleta nova, (i) corrigir o decodificador/taxas dos formatos `buy` 492/500/504/507 B e `sell` 441 B, (ii) pré-registrar um único filtro simples motivado pela Frente 3 (excluir carteiras *spray* multi-pool e pools `< 50 SOL`, sem grafo ainda) e (iii) coletar **dados novos** em infra gratuita (OCI Always Free) com critério objetivo de parada definitiva se o portfólio líquido continuar negativo.

---

## Reprodução e artefatos

- Executor: `tools/p0_pumpswap/capacity_audit.py`
- Testes: `tools/p0_pumpswap/test_capacity_audit.py`
- Dados completos: [2026-12-14-capacity-audit.json](2026-12-14-capacity-audit.json)

```bash
python3 -B -m tools.p0_pumpswap.capacity_audit \
  --out maelstrom-docs/raw/processed/2026-12-14-capacity-audit.json
```
