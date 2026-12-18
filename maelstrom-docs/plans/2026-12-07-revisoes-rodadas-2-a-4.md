# Maelstrom — Revisões das Rodadas 2–4 e Retomada da Rodada 5

## Ponto de retomada
**Rodada 5 recebida e registrada em 2026-12-08.** Respostas 22–26 arquivadas como [síntese](../raw/processed/2026-12-08-maximus-rodada-5-sintese.md). O protocolo de avaliação está em [draft](../plans/2026-12-08-protocolo-avaliacao.md) e a [Rodada 6](../plans/2026-12-08-rodada-6-maximus.md) está pronta para revisão adversarial. Nenhuma meta financeira ou decisão técnica nova foi selada.

O produto continua definido por D-001 e a documentação por D-002. Nenhum universo, banco de dados, provedor, threshold, política de saída, orçamento ou piloto foi aprovado nas respostas de Maximus. O trabalho segue documental, sem bot/programa implementado ou rentabilidade medida.

## Natureza deste registro
Síntese das revisões **do assistente** realizadas no chat em 2026-12-07; não é resposta de Maximus nem decisão do fundador. Registros das respostas recebidas estão abaixo, claramente marcados como sínteses, não transcrições literais. As mensagens integrais destas quatro respostas permanecem no chat.

- [Corrigenda da Rodada 1](../raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md).
- [Rodada 2](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md).
- [Rodada 3 e correções da Rodada 2](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md).
- [Rodada 4 e correções da Rodada 3](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md).

## Revisão da corrigenda da Rodada 1
Considerada suficiente para avançar com ressalvas: corte de informação por disponibilidade real, não só slot anterior; ground truth do grafo não pode ser baseado na própria heurística; profundidade por tipo de pool; benefício incremental separado de lucro absoluto; critérios conservadores de write-off e orçamento de dados explícitos. As perguntas 6–11 foram ajustadas no chat, sem escolher recorte ou valores.

## Revisão da Rodada 2
Pontos úteis: descoberta delimitada/contínua, desempenho copiável, grafo mínimo, AFLC e quatro braços comparáveis. Conferência aritmética do exemplo resultou em aproximadamente +0,100097 SOL/+4,9924%, sob a trajetória hipotética da fonte.

Correções pedidas antes da Rodada 3:
1. Coassinatura/SetAuthority não provam mesmo controlador.
2. Retenção `saldo atual/compras da janela` pode aprovar venda de estoque antigo.
3. Invalidar sinal não cancela automaticamente transação enviada.
4. Rejeitados lucrativos não refutam filtro sob capital finito; comparar portfólios.
5. Simulador deve explicitar o estado contrafactual após nossas ordens.
6. Reduzir AFLC inicial e testar componentes separadamente.

A Parte 0 da Rodada 3 responde a esses pontos. A fórmula de retenção passa a excluir estoque inicial/entradas externas; rótulos mudam; sinal e transação se separam. Algumas soluções exigiram os refinamentos seguintes.

## Revisão da Rodada 3
Conferência dos cenários com Decimal, sem dados reais: A +1,613046 SOL/+80,2910%; B com fatia de 70% −1,591845 SOL/−79,3146%. Moeda USD varia conforme as taxas de câmbio ilustrativas. O cálculo é correto sob hipóteses; não é prova de lucro.

Correções pedidas antes da Rodada 4:
1. Assinatura/metadados/contexto são a unidade de reconciliação; saldo da ATA não prova ausência de execução.
2. Write-off não remove tokens; separar contabilidade, custódia, reentrada e recuperação.
3. Justificar fatiamento: no estado citado, vender 100% renderia 0,612400 SOL brutos, contra 0,431155 da fatia de 70%. Distinguir impacto, slippage e decisão de fatiar.
4. Retenção é proxy conservadora, com inventário inicial, transferências, dados faltantes e clusters mutáveis.
5. Modos contrafactuais são cenários, não limites garantidos; considerar operações históricas inviáveis no estado alterado.
6. Separar contabilidade exata, características observáveis e previsão estatística.
7. Separar controles necessários de filtros experimentais e registrar variantes.

A Parte 0 da Rodada 4 incorpora correções. Venda integral emergencial vira recomendação de Maximus; o assistente mantém a ressalva de que não é regra universal demonstrada.

## Revisão da Rodada 4 — Pendências vigentes
| ID local | Ajuste pedido pelo assistente | Estado ao aguardar Rodada 5 |
|---|---|---|
| R4-01 | Testar lucro absoluto versus piso econômico separadamente do delta do grafo; poder para superar zero não é poder para superar MESE | Aguardando incorporação |
| R4-02 | Herfindahl mede concentração/diversidade, não número automático de observações independentes; bootstrap não inventa regimes ausentes | Aguardando incorporação |
| R4-03 | `M_total` é rastreabilidade, não correção universal de exploração adaptativa; IC convencional repetidamente consultado requer método apropriado ou avaliações planejadas | Aguardando incorporação |
| R4-04 | Decomposição live/sim precisa de convenção sem dupla contagem; residual começa não explicado; A/B deve considerar interferência e separar impacto mecânico de reação manipulativa | Aguardando incorporação |
| R4-05 | Dados/adaptadores por programa/versão; saldos de vault não garantem estado completo; separar falhas incluídas, preflight e nunca incluídas | Aguardando incorporação |
| R4-06 | Replay deve reproduzir recebimento, processamento, temporizadores e conhecimento; monotônico não equivale a relógio UTC sincronizado | Aguardando incorporação |
| R4-07 | Venda integral emergencial é política candidata; thresholds fixos no teste não são ótimos comprovados; write-off não devolve caixa nem apaga resíduo | Aguardando incorporação |

Esses IDs organizam a revisão, **não são decisões D-NNN**. Não encerrar automaticamente o projeto, aprovar capital ou converter critérios estatísticos em regras financeiras do fundador.

## Abertura enviada/sugerida no chat para a Rodada 5
O assistente recomendou seguir para as perguntas 22–26 com os sete ajustes R4-01 a R4-07 incorporados. Não houve contato externo automatizado com Maximus; o fundador traz as respostas.

### Perguntas 22–26 — Referência para conferência da próxima resposta
22. Política de sizing enquanto a vantagem é incerta; quando limites simples ou Kelly fracionado são justificáveis.
23. Limites além de q: exposição por token, cluster, narrativa, pool e carteira; correlação.
24. Gasto, exposição e perda: quais controles on-chain independem de preço externo e quais são off-chain.
25. Capacidade: como aumentar tamanho experimentalmente e medir deterioração de execução/retorno.
26. Redução, pausa e retomada: perda normal, regime, falha de dados/engenharia e risco de parar/voltar nos momentos errados.

O texto original das perguntas permanece no [questionário](2026-12-07-perguntas-planejamento-maximus.md). Esta lista é roteiro de retomada, não outro questionário concorrente.

## Decisões ainda necessárias
- Universo inicial e um ou mais programas/tipos de pool; orçamento de dados e infraestrutura.
- Banca, grade de q, moeda de avaliação, caixa para taxas e tolerância de perdas/exposição/concentração.
- Piso de lucro absoluto e benefício incremental exigido do grafo, com unidades e horizonte.
- Política candidata congelada de entrada/saída, retries, emergência, write-off/recuperação e retomada.
- Método estatístico, janelas, avaliações sequenciais/planejadas e orçamento de variantes/tempo.
- Custódia e proteções mínimas antes de qualquer piloto; desenho completo on-chain ainda aberto.

## Evidência técnica realmente consultada nesta sessão
- [Artigo v2](https://arxiv.org/html/2601.08641v2), conforme a [página de evidência](../wiki/evidencia-estudo-copy-trading.md).
- [Solana — getSignatureStatuses](https://solana.com/docs/rpc/http/getsignaturestatuses): cache recente e opção de busca histórica.
- [Solana — confirmação e expiração](https://solana.com/developers/guides/advanced/confirmation): blockhash, lastValidBlockHeight e contexto RPC.
- Aritmética de exemplos conferida por cálculo decimal na sessão; não é simulação de execução do runtime.

Não houve reprodução do artigo, backtest, estudo de poder, benchmark de provedores, validação de adaptadores DEX ou uso de capital. Solidus/Jupiter permanecem sem conferência primária. Sem novas decisões seladas.
