---
titulo: "Validação em Shadow Mode"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: []
supersede: []
---

# Validação em Shadow Mode

Shadow mode propõe observar sinais e simular nossas operações ao vivo para avaliar resultado líquido executável antes de arriscar capital.

**Hub:** conecta desempenho observado a decisões de implementação e risco.

## O que medir
A fonte pede atraso em slots e PnL após taxas/slippage. Para não reproduzir o preço privilegiado da carteira-alvo, a simulação precisa usar o estado disponível após nosso atraso de observação e montagem, com tamanho de posição e capacidade de liquidez compatíveis.

Registro mínimo proposto nesta ingestão: sinal e justificativa, versão dos filtros, slot/horário observado, preço/estado usado, tamanho hipotético, custos, resultado da política de saída e eventos que tornariam a ordem inexequível. Registrar sinais rejeitados ajuda a entender o efeito dos filtros.

## Critérios de evidência ainda abertos
- Calcular resultado líquido de trades e resultado da operação após infraestrutura separadamente.
- Avaliar distribuição de perdas, drawdown, concentração por token/cluster e falhas de execução, além da média de lucro.
- Separar descoberta e calibração da avaliação futura, sem usar informação que só ficou conhecida depois.
- Incluir ativos sem sucesso, liquidez desaparecida e períodos ruins, reduzindo viés de sobrevivência.
- Escolher tamanho de amostra, duração, intervalos de incerteza e critérios de avanço/pausa antes de afirmar que existe edge.

Esses critérios são propostas de validação derivadas dos limites da fonte. Ainda não há protocolo estatístico aprovado ou dataset disponível.

## Experimentos propostos na Rodada 1
Maximus propôs seleção histórica de carteiras (H1), simulação de atraso/custos (H2) e avaliação adversarial seguida de piloto (H3). O exemplo de 30 dias de seleção e 30 de teste é um desenho exploratório, não uma garantia de evidência suficiente. As três hipóteses e qualquer piloto continuam em discussão.

A revisão pediu medir o retorno copiável condicionado ao evento, não usar exclusivamente o PnL agregado do alvo como condição necessária de toda a estratégia. A corrigenda da Rodada 1 aceita essa reformulação e inclui H1b de habilidade histórica como hipótese subordinada. Não houve validação empírica ou decisão do fundador sobre o algoritmo.

## Comparações e etapas propostas atualmente
| Braço | Conteúdo |
|---|---|
| B0 | Preço, volume, profundidade executável e idade |
| B1 | Carteira selecionada, compra simples |
| B1b | Mesma seleção + acumulação A0 sem grafo |
| Candidato | B1b + vínculos/cobertura/contra-fluxo do grafo |

Manter capital, limites, política de fila e execução/saída comparáveis; incluir custos incrementais reais. B1b permite isolar o grafo sem alterar simultaneamente a regra de acumulação. O efeito é o da configuração simulada sob hipóteses, não uma lei causal universal.

M0: dados/simulador; M1: grafo/rótulos; M2: comparação de braços; M3: capacidade/latência/saídas; M4: forward shadow. Testar B0/B1/B1b antes do grafo é proposta de M2 parcial; M2 completo depende de M1. O piloto real vem depois, com controles e evidência próprios; não é liberado pelo nome de uma etapa.

Detalhes estatísticos pertencem ao [protocolo de validação](protocolo-estatistico.md). Dataset/replay em [ingestão](ingestao-dados-solana.md); estados contrafactuais e diferença live/sim em [simulação](simulacao-contrafactual.md).

## Gate da Fase 0 aprovado

Antes de qualquer coletor longo ou shadow, a [sonda P0](../plans/2026-12-08-fase-0-pumpswap.md) verifica se a rota gratuita observa PumpSwap, enriquece transações com metadados/ALT e detecta lacunas contra blocos amostrados. O resultado será classificado como viável, recuperável com lacunas ou inviável na rota gratuita.

Esse gate é de dados, não de rentabilidade. **Não há capital real nesta fase.** Um resultado favorável apenas autoriza propor o próximo experimento; não libera piloto, aporte ou Rodada 6 como substituta de evidência.

**Status em 2026-12-08:** a [P0](viabilidade-coleta-p0.md) obteve cobertura exata de assinaturas em cinco slots internos e decodificou Buy/Sell em 99,33% das invocações Pump bem-sucedidas. Entretanto, a ordem de chegada no WebSocket não reproduziu a ordem intrasslot (193 inversões), `getTransaction` sofreu HTTP 429 após ~10 amostras e `blockSubscribe` não está disponível. O volume bruto medido foi ≈132 GB/dia.

Não iniciar coleta longa, shadow ou gasto. A rota gratuita testada só apoia uma amostra curta de eventos, com ordem de slot e cobertura parcial explicitamente aceitas. A escolha entre amostra sem custo, teste com conta gratuita e cotação paga continua com o fundador. O primeiro harness B0/B1/B1b foi executado apenas como dry-run; ver [Harness B0/B1/B1b](harness-b0-b1b-pumpswap.md). O próximo passo está no [protocolo de avaliação](../plans/2026-12-08-protocolo-avaliacao.md), ainda draft.

## Integridade temporal e incerteza
- Construir universo, grafo, rótulos e características com os dados conhecidos em cada instante. O resultado de uma posição ainda aberta não pode entrar antecipadamente no histórico do alvo.
- Incluir tokens que depois morreram e evitar escolher retrospectivamente “sobreviventes”. Idade e liquidez já observadas são condições diferentes de sobrevivência futura.
- Considerar dependência entre trades, tokens, clusters e períodos; janelas deslizantes sobrepostas não equivalem a amostras independentes.
- Separar calibração e teste futuro, registrar múltiplas tentativas e evitar ajustar repetidamente contra o mesmo teste.
- Distinguir evidência favorável, desfavorável e insuficiente, com benefício econômico mínimo e orçamento definidos antes da avaliação conclusiva.

A análise deve combinar resultado por operação com resultado da carteira ao longo do tempo, frequência, exposição, drawdown, concentração, capacidade e OPEX. Filtrar mais não garante vantagem maior. Um live-to-sim gap pode apontar modelo/dados incompletos ou falha operacional, não necessariamente reação adversarial. Ver [critérios de avanço e interrupção](criterios-avanco-interrupcao.md).

## O conflito dos sete dias
A conversa sugere sete dias de shadow mode, depois menciona 7–14 dias e promoção de carteiras após sete dias positivos. Tempo decorrido não substitui quantidade e diversidade de observações. Nenhuma dessas janelas comprova lucro futuro ou autoriza capital real automaticamente.

## Testes técnicos propostos
Os exemplos on-chain sugerem LiteSVM/Mollusk e testes concorrentes em validator local/Surfpool. Devem verificar autoridade, limites, atomicidade, ciclo de posição e recuperação de estado. Não há evidência de execução desses testes. Validar uma proteção técnica e validar uma estratégia lucrativa são entregas distintas.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 500–518, 549, 1047–1062, 1092–1096 e 1241–1255. O detalhamento de evidência acima é análise/proposta desta ingestão.
- [Rodada 1 recebida](../raw/processed/2026-12-07-maximus-rodada-1.md), respostas 1, 4 e 5; [devolutiva](../plans/2026-12-07-devolutiva-rodada-1-maximus.md). Registram a proposta inicial e os primeiros pedidos de ajuste do assistente; o desenvolvimento posterior consta nas fontes seguintes.
- [Corrigenda da Rodada 1 — síntese](../raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md); [Rodada 2 — síntese](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md), braços M0–M4; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), respostas 17–21; [revisões atualizadas](../plans/2026-12-07-revisoes-rodadas-2-a-4.md). Parte dos esclarecimentos foi recebida; R4-01 a R4-07 seguem pendentes ao aguardar a Rodada 5.

## Páginas relacionadas
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Gestão de Risco](gestao-risco.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Infraestrutura e Custos](infraestrutura-custos.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
- [Estudo de Copy Trading — Alcance da Evidência](evidencia-estudo-copy-trading.md)
- [Protocolo Estatístico de Validação](protocolo-estatistico.md)
- [Simulação Contrafactual de Execução](simulacao-contrafactual.md)
- [AFLC — Sinal Candidato de Acumulação](sinal-aflc.md)
