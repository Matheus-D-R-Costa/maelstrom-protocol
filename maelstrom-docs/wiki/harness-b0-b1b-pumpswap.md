---
titulo: "Harness B0/B1/B1b — Dry-Run PumpSwap"
tipo: wiki
status: active
atualizado: 2026-12-22
decisoes: [D-003, D-004]
supersede: []
---

# Harness B0/B1/B1b — Dry-Run PumpSwap

O primeiro harness offline executou os três baselines sobre a amostra de 60 s. Ele validou o pipeline, mas não demonstrou vantagem econômica: B1b só ficou positivo antes de custos, com resultado concentrado em poucos eventos.

**Hub:** conecta a amostra validada à primeira comparação de sinais e fixa o que o experimento não pode concluir.

## Como foi executado

Entrada: [amostra limpa de eventos](amostra-p0a-pumpswap.md), somente transações bem-sucedidas de Buy/Sell.

Configuração de engenharia:
- aquecimento: **30 s**;
- sinais avaliados depois do aquecimento;
- horizonte de saída: **10 s**;
- custo fixo ilustrativo: **0 bps** e **100 bps** por round trip;
- janela de acumulação B1b: **15 s**;
- mínimo de compras anteriores para B1b: **1**.

Os baselines provisórios:
- **B0:** qualquer Buy bem-sucedido após o aquecimento.
- **B1:** Buy de carteira com pelo menos 2 compras no aquecimento (atividade, não desempenho comprovado).
- **B1b:** B1 com pelo menos uma compra anterior da mesma carteira na mesma pool nos 15 s anteriores e nenhuma venda no mesmo intervalo.

Entrada pelo primeiro evento posterior da mesma pool; saída pelo primeiro evento após o horizonte. Não há simulação do nosso impacto nem carteira de capital.

## Correção material — 2026-12-08

O harness anterior cobrava **2× `fee_bps`**. O parâmetro documentado como 100 bps por round trip foi aplicado como 200 bps. Isso invalida os valores líquidos das seções históricas abaixo; a conclusão qualitativa continua, mas os números precisam ser lidos no [relatório corretivo](../raw/processed/2026-12-08-corrected-audit.md).

Após corrigir custo, entrada `slot+1`, deduplicação por pool, censura de borda e outlier, B1b teve medianas de **+0,0026% a +0,0037%** sem custos e **−0,9963% a −0,9974%** com 100 bps reais. A orientação por metadados de pool ainda não foi aplicada, pois a consulta em massa foi evitada por rede.

## Resultado histórico (pré-correção)

## Resultado sem custo (pré-correção)

| Classe | Sinais | Com saída | Sem saída | Média líquida | Mediana | Acerto |
|---|---:|---:|---:|---:|---:|---:|
| B0 | 3.108 | 1.822 | 1.286 | **−0,510%** | ≈0,000% | 49,7% |
| B1 | 892 | 547 | 345 | **−0,069%** | −0,047% | 42,0% |
| B1b | 168 | 108 | 60 | **+0,122%** | +0,0017% | 68,5% |

B1b teve resultado positivo no bruto, mas os top 5% dos trades contribuíram **108% do total líquido**; o restante, somado, foi negativo. Isso é fragilidade, não robustez.

## Resultado com 100 bps (pré-correção; cobrança dupla)

| Classe | Média líquida | Mediana | Acerto |
|---|---:|---:|---:|
| B0 | **−2,510%** | −2,000% | 12,3% |
| B1 | **−2,069%** | −2,047% | 3,5% |
| B1b | **−1,878%** | −1,998% | 2,8% |

Os 100 bps são um exercício; a execução real pode ser melhor ou pior. O ponto é que B1b não tem margem demonstrada para absorver custos.

## Campanha piloto — três janelas (histórica, pré-correção)

Três janelas de 60 s foram coletadas na mesma sessão, separadas por 60 s. A configuração do harness foi mantida congelada.

### Medianas por janela

| Janela | B0 0 bps | B1 0 bps | B1b 0 bps | B1b 100 bps |
|---|---:|---:|---:|---:|
| W1 | +0,000% | +0,000% | **+0,814%** | −1,186% |
| W2 | +0,000% | +0,000% | **+0,007%** | −1,993% |
| W3 | −0,035% | −0,069% | **+0,002%** | −1,998% |

Sem custos, B1b teve mediana positiva nas três janelas, mas em W2/W3 a magnitude foi próxima de zero. Com 100 bps ilustrativos, nenhuma classe teve mediana positiva em qualquer janela.

A janela W3 contém um outlier extremo: a média de B0/B1 passou de 3.770%/4.654%, enquanto a mediana ficou negativa. Média sozinha é inutilizável.

### Leitura

- A coleta e o harness funcionam em janelas repetidas.
- O resultado bruto de B1b é pequeno e não sobrevive ao cenário de custo.
- As janelas são do mesmo período; não representam regimes distintos.
- O resultado não justifica otimizar parâmetros nem avançar para capital.

## Como ler o resultado

| Campo | Significado |
|---|---|
| `signals` | eventos que satisfizeram a classe |
| `matched` | sinais com entrada e saída observadas |
| `missing_forward` | sinais sem evento futuro suficiente; lacuna de amostra |
| `mean` | média aritmética; sensível a um único outlier |
| `median` | valor central; preferir para distribuições assimétricas |
| `trimmed_mean_1pct` | média removendo 1% de cada cauda; robustez intermediária |
| `mean_excluding_top_1pct` | média sem os maiores 1%; mostra dependência de outliers |
| `p10` / `p90` | cauda de perdas e ganhos |
| `hit_rate` | fração de retornos líquidos positivos |
| `top5_multiple_of_total` | quanto os 5% melhores contribuem para o total positivo; >1 significa que o restante é negativo |
| `main_driver` | `outlier` quando a média é dominada por poucos extremos |

**Nunca leia só a média.** Uma janela pode parecer lucrativa por um único evento; verifique mediana, média aparada, p10, concentração e número de saídas.

## O que seria um resultado bom

Não há um número aprovado. Para merecer continuidade, um resultado precisaria, no mínimo:

1. **Sobreviver a custos realistas**, não apenas a zero ou 10 bps.
2. Ter **mediana líquida positiva** e média aparada positiva, não só média bruta.
3. Repetir o sinal em **janelas independentes**, não em uma única janela.
4. Mostrar **B1b melhor que B0 e B1** de forma consistente, não apenas em uma métrica.
5. Não depender dos **top 1–5%** dos eventos nem de um único token/carteira.
6. Ter **saídas suficientes** e poucas lacunas; amostra efetiva precisa ser declarada.
7. Passar por **ordem/execução** e por uma avaliação fora da amostra, com critérios pré-registrados.

Um resultado assim ainda autorizaria apenas um próximo experimento — não capital real, shadow ou compra de infraestrutura.

## O que o harness entregou

- Código determinístico para B0/B1/B1b, com testes.
- Métricas de sinal: contagens, cobertura de saída, mediana, média, percentis e acerto.
- Comparação sensível a custo.
- Exposição da fragilidade por concentração.
- Uma base reutilizável para amostras maiores.

## O que não pode ser concluído

- **Rentabilidade:** a amostra pós-aquecimento tem apenas 30 s e 108 saídas B1b.
- **Vantagem B1b:** resultado bruto positivo com forte concentração pode ser ruído.
- **Custos reais:** 0 e 100 bps são cenários, não executor.
- **Execução:** não simula entrada/saída de tamanho real, slippage, falhas ou impacto.
- **Ordem intrasslot:** entrada/saída usam ordem de chegada, não `tx_index`.
- **Seleção de carteiras:** B1 usa atividade no aquecimento, não PnL fora da amostra.
- **Portfólio:** não há capital finito, exposição simultânea ou drawdown de carteira.

## Próximo gate

**Registro histórico de 2026-12-08:** as etapas sugeridas abaixo foram seguidas por campanhas e auditorias posteriores; não são autorização atual para retomada. D-006 encerrou a campanha de acumulação e D-007/D-009 restabeleceram o encerramento formal. O resultado da campanha micro-fluxo está nas fontes abaixo.

O harness está pronto e a campanha de três janelas confirmou o que ele deve fazer: expor fragilidade. O próximo passo não é “otimizar parâmetros”, mas **obter janelas em períodos realmente distintos**. Sem diversidade temporal e de regime, B0/B1/B1b continua sendo validação de engenharia. O desenho proposto está no [protocolo de avaliação](../plans/2026-12-08-protocolo-avaliacao.md), ainda draft.

A ordem recomendada é:

1. coletar janelas adicionais em horários/regimes distintos, registrando lacunas;
2. rerodar o mesmo harness congelado, sem ajustar parâmetros nos dados de avaliação;
3. só então investigar se o grafo/incremento B1b merece um experimento separado.

Nenhum gasto, capital ou OCI foi usado.

## Fonte

- Resultados iniciais: [0 bps](../raw/processed/2026-12-08-p0a-harness-dryrun-0bps.json) e [100 bps](../raw/processed/2026-12-08-p0a-harness-dryrun-100bps.json).
- Campanha de três janelas (pré-correção): [summary.json](../raw/processed/2026-12-08-campaign1/summary.json) e [relatório](../raw/processed/2026-12-08-campaign1.md).
- Auditoria corrigida: [relatório](../raw/processed/2026-12-08-corrected-audit.md) e [resultados](../raw/processed/2026-12-08-corrected-audit/).
- Auditoria final das 12 janelas: [relatório](../raw/processed/2026-12-09-microflow-audit.md), [resumo](../raw/processed/2026-12-09-microflow-audit/summary.json) e [resultados](../raw/processed/2026-12-09-microflow-audit/). B1b bruto ~+0,08%, negativo a 25 bps e sem vantagem sobre B0/B1; micro-fluxo rejeitado.
- Código: `tools/p0_pumpswap/harness.py`; testes em `tools/p0_pumpswap/test_harness.py`.
- [Amostra P0-A](amostra-p0a-pumpswap.md) · [Plano](../plans/2026-12-08-fase-0-pumpswap.md) · D-003/D-004 em [decisões](../DECISIONS.md).

## Páginas relacionadas

- [P0-A — Amostra Limitada de Eventos PumpSwap](amostra-p0a-pumpswap.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Estratégia de Acumulação](estrategia-acumulacao.md)
- [Protocolo Estatístico de Validação](protocolo-estatistico.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
