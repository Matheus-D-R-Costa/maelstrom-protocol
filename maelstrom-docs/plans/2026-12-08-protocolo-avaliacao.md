# Protocolo de Avaliação — Fase 1 B0/B1/B1b

**Status:** draft; **micro-fluxo escolhido pelo fundador em 2026-12-08**. Limiares abaixo em revisão após auditoria corretiva; não são decisões seladas.
**Escopo:** testar se B1b tem vantagem executável sobre B0/B1 no PumpSwap, sem otimizar parâmetros nos dados de avaliação. Não autoriza capital real.

## Hipótese

> Informação disponível até o instante da decisão, baseada em atividade de carteiras e acumulação mínima, produz retorno líquido positivo e superior aos baselines depois de custos conservadores, e o efeito se repete em janelas independentes.

B0, B1 e B1b permanecem os definidos no [harness](../wiki/harness-b0-b1b-pumpswap.md). O grafo ainda não entra nesta fase.

## Unidade de evidência

A unidade principal é a **janela independente**, não o trade individual. Trades dentro da mesma janela, pool, token ou período compartilham regime e eventos; tratá-los como observações independentes infla a evidência.

Cada janela deve produzir métricas próprias. A avaliação compara as métricas por janela e reporta a distribuição entre janelas.

## Dados

- **12 janelas** de 60 segundos, distribuídas em **pelo menos 3 dias** e **4 faixas de horário**.
- As janelas não serão escolhidas pelo resultado; o calendário é definido antes.
- Lacunas, falhas de conexão e janelas incompletas serão registradas e não “consertadas” com outro horário escolhido a posteriori.
- A campanha atual de 3 janelas é **piloto de engenharia**, não conjunto de avaliação.
- Nenhuma coleta contínua ou noturna sem autorização explícita.
- Dados são públicos e somente leitura; nenhuma transação ou chave privada.

O número de 12 é um orçamento inicial de pesquisa, não uma garantia de poder estatístico. Se a variância entre janelas for grande, o resultado pode ser inconclusivo e exigir mais dados ou encerramento por orçamento.

## Estrutura temporal

- **Micro-fluxo escolhido:** aquecimento 30 s, horizonte 10 s, acumulação 15 s, mínimo de 1 compra anterior.
- Isso testa micro-movimento de 10 s, não acumulação de minutos/horas; a tese de acumulação continua sem teste nesta fase.
- Nenhum parâmetro será ajustado depois de ver os resultados das 12 janelas.
- Todas as 12 janelas são tratadas como avaliação out-of-sample, pois o harness já foi escolhido antes delas.
- Se uma alteração for inevitável por bug, a decisão será registrada e as janelas afetadas serão marcadas; não serão misturadas silenciosamente.

## Métricas e metas propostas

### Primária: edge por trade

- **Métrica:** mediana do retorno líquido por sinal, avaliada dentro de cada janela e resumida entre janelas; complementada por retorno de portfólio equiponderado sem sinais sobrepostos e pela diferença pareada `B1b − B1/B0`.
- **Gate de pesquisa (revisado):** retorno líquido positivo após custos mínimos medidos nos próprios dados (taxas da pool, impacto de q, taxa de rede) e sobrevivência a atraso/custo. Não usar 0,25% arbitrário.
- **1–2% líquido por trade não será o critério padrão.** É uma meta aspiracional que selecionaria movimentos raros e pode eliminar a frequência necessária. Pode ser adotada como alvo de uma estratégia de baixa frequência, mas não como gate universal.

### Secundária: portfólio

- **Meta de negócio proposta:** ≥1% ao mês líquido sobre capital alocado, depois de custos, taxas e OPEX, com drawdown e exposição definidos pelo fundador.
- Com capital de R$ 100, 1% ao mês equivale a R$ 1: isso serve para teste técnico, não para cobrir infraestrutura. A meta de OPEX exige capital maior ou outro modelo de receita.

### Moeda

- Edge primário em **SOL**, moeda nativa das pools relevantes.
- Reportar USD e BRL usando as conversões efetivas de cada fluxo.
- A decisão de negócio deve considerar o resultado final na moeda de financiamento e o OPEX; um ganho em SOL pode não ser ganho em BRL/USD.
- Não escolher a moeda depois de ver qual ficou positiva.

### Custo

- **0 bps:** diagnóstico de sinal bruto.
- **100 bps por round trip:** estresse conservador ilustrativo.
- Custos reais serão medidos depois; o cenário de 100 bps não é uma estimativa de execução.
- O resultado precisa ser lido com mediana, média aparada, p10, hit rate, `missing_forward`, concentração e `main_driver`.

## Regra de decisão proposta

Avaliar as 12 janelas em conjunto, sem selecionar as melhores.

**Favorável preliminar (em revisão):**
- B1b tem mediana líquida positiva e melhora pareada sobre B0/B1 na maioria das janelas, com magnitude compatível com o custo;
- média aparada B1b positiva;
- nenhuma janela, token ou carteira concentra a maior parte do resultado;
- `missing_forward`, cobertura, Leave-One-Out em janela/pool/carteira e entrada `slot+1` são reportados e compatíveis com a leitura.
- A regra antiga “8/12” não é usada isoladamente: sob p=0,5, ela tem ~19,4% de chance por acaso.

**Desfavorável:**
- mediana B1b não supera B1/B0 de forma consistente; ou
- o resultado desaparece no cenário conservador; ou
- a aparente vantagem depende de poucos outliers; ou
- a amostra efetiva é insuficiente por lacunas.

**Inconclusivo:**
- os critérios não são atingidos nem rejeitados por falta de janelas, variância, lacunas ou concentração.

Mesmo “favorável preliminar” autoriza apenas desenhar shadow mode; não capital real.

## O que justificaria capital real

1. Protocolo favorável e fora da amostra.
2. Custo e execução modelados com dados reais de taxas, prioridade, slippage, falhas e saídas.
3. Capacidade demonstrável no tamanho pretendido.
4. Shadow em tempo real sem divergência crítica de dados.
5. Micro-piloto com perda máxima aceita, reconciliação e kill-switch testados.
6. Decisão explícita do fundador, separada da decisão técnica.

## Riscos e limitações

- 12 janelas de 60 s podem ser pouco para conclusão estatística.
- A ordem intrasslot não é exata no WebSocket.
- Entrada usa a próxima observação; não simula impacto da nossa ordem.
- O harness não tem capital finito, exposição agregada ou drawdown de portfólio.
- B1 é atividade de carteira no aquecimento, não habilidade comprovada.
- A amostra pública pode ter lacunas e não tem SLA.
- A coleta de dados públicos é read-only, mas tem volume de rede e depende dos termos do provedor.

## Aprovação necessária antes da coleta

- Confirmar ou alterar `MESE_trade` e `MESE_month`.
- Confirmar a moeda de avaliação principal/secundária.
- Confirmar a meta de 12 janelas e o calendário de 3 dias/4 faixas.
- Confirmar o teto de custo/OPEX e o drawdown máximo.
- Aprovar que nenhuma janela será escolhida por resultado.

## Resultado do micro-fluxo — 2026-12-09

A campanha de 12 janelas foi concluída e auditada com orientação de pool normalizada por metadados (20 chamadas únicas, 1.942 pools). B1b teve mediana bruta de **+0,0815%** por janela, mas:

- 25 bps: 2/12 medianas positivas; mediana **−0,1685%**;
- 50 bps: 0/12; mediana **−0,4185%**;
- 100 bps: 0/12; mediana **−0,9185%**.

B0/B1 tiveram desempenho bruto semelhante; B1b não superou os baselines. A taxa efetiva observada nos eventos é de **~30 bps por lado / ~60 bps round trip**, então o cenário de 25 bps round trip era otimista. Conclusão técnica: **micro-fluxo B1b desfavorável**; não otimizar nos mesmos dados nem autorizar capital. A próxima tese é acumulação em horizonte de minutos, com [pré-registro](2026-12-09-accumulation-campaign.md), janela técnica e campanha próprios. Ver [auditoria final](../raw/processed/2026-12-09-microflow-audit.md) e [Rodada 7](2026-12-09-rodada-7-maximus.md).

## Fonte

[Rodada 5](../raw/processed/2026-12-08-maximus-rodada-5-sintese.md) · [harness](../wiki/harness-b0-b1b-pumpswap.md) · [campanha piloto](../raw/processed/2026-12-08-campaign1.md) · D-003/D-004 em [decisões](../DECISIONS.md). Metas são propostas do segundo cérebro, não decisões seladas.
