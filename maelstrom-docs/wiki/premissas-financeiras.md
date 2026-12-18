---
titulo: "Premissas Financeiras e Evidência"
tipo: wiki
status: draft
atualizado: 2026-12-09
decisoes: []
supersede: []
---

# Premissas Financeiras e Evidência

Os retornos e probabilidades citados por Maximus são alegações sem comprovação apresentada e não constituem previsão financeira do Maelstrom.

**Hub:** mantém a ambição separada de evidência e de critérios de liberação.

## Números atribuídos à conversa
| Alegação de Maximus | Como interpretar nesta base |
|---|---|
| 25%–35% de chance de lucro consistente e 65%–75% de falhar/empatar | Estimativas subjetivas sem amostra/metodologia fornecida |
| 50%–60% de prejuízo e 15% de empate | Cenários apresentados, não probabilidades medidas do produto |
| Mês seco −15% a +5%; normal +15% a +40%; euforia +60% a +150%+ | Faixas ilustrativas, sem backtest ou histórico anexado |
| Ano +50% a +300%+ ou perda de 50%–100% | Não extrapolar como taxa esperada ou composta |
| Alvos com 14% por trade versus copiadores com 3% | Sem referência na primeira conversa; a Rodada 1 identificou arXiv:2601.08641v2. O estudo foi localizado, mas seu modelo não valida diretamente a execução do Maelstrom |
| US$ 3 mil → US$ 1 milhão exige ~333x | Relação aritmética aproximada; não demonstra caminho provável de acumulação |
| LP ativo pode gerar taxas de 1%–5% ao dia | Alegação sem demonstração; taxas brutas não equivalem a lucro líquido do LP |

Também aparecem “risco próximo de zero” para insiders e “risco direcional zero” para infraestrutura/MEV. São simplificações da fonte: não eliminam risco operacional, de inventário, contraparte ou perdas econômicas.

## Correção recebida na Rodada 1
Maximus retirou explicitamente as estimativas de chance de lucro e de retornos mensais/anuais por falta de base empírica. Os números históricos acima ficam preservados para rastreabilidade, não como premissas do planejamento. Também reconheceu que os thresholds sugeridos não são ótimos conhecidos.

O estudo 14%/3% agora tem atribuição verificável: o resumo e §4.4 informam 6.000 projetos, divergindo dos aproximadamente 4.000 citados pelo Maximus. O retorno do copiador em §5.4 usa o modelo de A.6 para a curva Pump.fun, com replicação imediata na mesma quantidade e sequência do alvo exógena. Ver [alcance da evidência](evidencia-estudo-copy-trading.md).

Os percentuais Solidus de 98,6% e aproximadamente 93% foram trazidos pela Rodada 1, mas o relatório primário não foi conferido nesta revisão. Não tratá-los como probabilidade de perda do universo do Maelstrom. Na corrigenda, Maximus reconhece que não verificou o link/PDF e retira a afirmação absoluta de inexistência de evidência pública auditada: nas fontes consultadas, não dispõe dessa comprovação para o produto. Não houve busca exaustiva.

## Exemplos das Rodadas 2–4 não são performance
As contas de cenários hipotéticos foram conferidas pelo assistente: seguidor da Rodada 2 aproximadamente +4,9924%; Rodada 3 A +80,2910%, B original −79,3146%. Na correção, vender toda a posição B no estado especificado teria reduzido a perda, mas isso não demonstra política universal de saída nem probabilidade dos cenários.

Fees, taxa DEX, trajetórias externas e câmbio foram premissas inventadas para ilustrar contabilidade. Os números não entram como expectativa, taxa-alvo ou calibração. Ver [registros e conferências](../plans/2026-12-07-revisoes-rodadas-2-a-4.md) e [contabilidade](contabilidade-posicoes.md).

## O que realmente importa medir

### Taxa fixa de rede: estimativa não é medição

Os exemplos de R$0,90–1,80 por ciclo, 0,001–0,002 SOL e a consequente inviabilidade universal de R$10 por trade não foram medidos no Maelstrom. Uma [auditoria offline](../raw/processed/2026-12-09-gap-cost-risk-adjustments.md) de amostras antigas encontrou seis transações bem-sucedidas com `meta.fee` mediano de **12.024 lamports (0,000012024 SOL) por transação**. Isso é evidência local de rede, não custo por trade ou por round trip, nem garantia de inclusão competitiva.

Dez consultas indisponíveis não foram tratadas como taxa zero. As taxas de transações falhas foram separadas. `meta.fee` não cobre automaticamente tips, rent ou taxas DEX; a prioridade já está incluída e não deve ser somada duas vezes. O piso de banca de R$500 continua uma política de D-005, não um mínimo econômico demonstrado por essa amostra.

Expectativa por operação depende dos ganhos, perdas e suas probabilidades, descontando execução. O resultado da operação ainda precisa absorver infraestrutura. PnL em SOL e patrimônio em moeda fiduciária não são a mesma métrica, pois o próprio SOL varia de preço.

A fonte reconhece viés de sobrevivência, atraso estrutural, impacto de preço e mudança de regime; esses mecanismos podem consumir o ganho observado na carteira-alvo. Nenhuma taxa mensal positiva é uma propriedade garantida de um sistema de copy trading.

## Ambição do fundador
O fundador quer construir o produto e busca um resultado financeiro relevante. Seu pedido histórico de pensar em um sistema “sempre lucrativo” expressa ambição, não prova de que isso seja possível nem decisão de prometer retorno. D-001 não sela metas de rendimento, probabilidades ou capital inicial.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 530–536, 1070–1138, 1146–1167, 1191–1199 e 1219–1255. A classificação inicial foi feita sem validação externa.
- [Rodada 1 recebida](../raw/processed/2026-12-07-maximus-rodada-1.md), correções iniciais e resposta 1; artigo conferido diretamente conforme [nota de evidência](evidencia-estudo-copy-trading.md).
- [Corrigenda da Rodada 1 — síntese](../raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md), retratações; [Rodada 2 — síntese](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md), exemplo; [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md), cenários A/B; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), comparação de saída integral.

## Páginas relacionadas
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Infraestrutura e Custos](infraestrutura-custos.md)
- [Gestão de Risco](gestao-risco.md)
- [Escala e Monetização](escala-monetizacao.md)
- [Estudo de Copy Trading — Alcance da Evidência](evidencia-estudo-copy-trading.md)
