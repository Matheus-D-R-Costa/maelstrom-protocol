# Maelstrom — Perguntas de Planejamento para Maximus

> **Acompanhamento:** respostas até a Rodada 4 recebidas. **Rodada 5 (22–26) aguardada**, incorporando as ressalvas vigentes. Consulte as [revisões e o ponto de retomada](2026-12-07-revisoes-rodadas-2-a-4.md). O questionário abaixo preserva as 40 perguntas originais; não representa aprovação das propostas recebidas.

## Contexto e formato das respostas

Estamos planejando o Maelstrom: copy trading de memecoins na Solana orientado por grafos, acumulação e gestão de risco, com inteligência off-chain e propostas de proteção on-chain. Essa direção está definida; algoritmo, universo inicial, arquitetura e parâmetros ainda estão abertos.

Queremos transformar a ideia em hipóteses testáveis e especificações executáveis. Ainda não temos bot, histórico próprio ou rentabilidade comprovada.

Em suas respostas:
- Separe fatos verificáveis, hipóteses e recomendações.
- Para afirmações empíricas, cite fonte, data e limitações. Se não tiver evidência, diga.
- Para cada recomendação, explique o mecanismo, como testar e o que a invalidaria.
- Identifique parâmetros que exigem calibração; não apresente números arbitrários como ótimos.
- Confronte suas respostas anteriores quando necessário.
- Não gere código ainda. Primeiro precisamos fechar o raciocínio, os requisitos e os critérios de aceitação.

**Modo de uso:** responder uma rodada por vez, usando as respostas e revisões anteriores como contexto. Para retomar, siga o acompanhamento acima; a sequência original começa na Rodada 1.

---

## Rodada 1 — De onde viria nossa vantagem?

**Objetivo:** definir por que o Maelstrom poderia ganhar depois dos custos.

1. **Qual é a hipótese mais forte de vantagem do Maelstrom?** Descreva a sequência causal entre informação observada, decisão de entrada e lucro líquido. Quem está pagando pelo nosso ganho, e por que essa oportunidade não desaparece imediatamente?

2. **Em quais situações seguir acumulação ainda oferece oportunidade depois da compra inicial do alvo?** Como distinguir pressão compradora futura de um movimento já precificado?

3. **Qual universo inicial você escolheria: curva pré-migração, pós-migração ou memecoins mais líquidas?** Compare oportunidade, competição, qualidade de dados, execução e capacidade de saída. Recomende um recorte específico e justifique.

4. **Quais três hipóteses essenciais precisam ser verdadeiras para essa estratégia funcionar?** Para cada uma, proponha o experimento mais barato que possa refutá-la.

5. **O que faria você concluir que devemos abandonar ou reformular essa estratégia?** Defina sinais de fracasso que não possam ser explicados indefinidamente como “falta de otimização”.

---

## Rodada 2 — Carteiras, grafos e acumulação

**Objetivo:** transformar conceitos interessantes em sinais observáveis.

6. **Como descobrir carteiras candidatas sem selecionar apenas quem acertou os vencedores recentes?** Descreva o universo de descoberta, os dados necessários e o tratamento das carteiras malsucedidas.

7. **Como calcular o desempenho realmente copiável de uma carteira?** Considere nosso atraso, tamanho, taxas, transferências, tokens recebidos fora de swaps, posições abertas e ativos sem liquidez de saída.

8. **Qual seria o menor funding graph útil?** Defina nós, arestas, profundidade histórica, expiração dos vínculos e níveis de confiança. Como evitar tratar usuários da mesma CEX como uma única entidade?

9. **Como detectar acumulação de forma operacional?** Especifique quais eventos contam, como medir fluxo líquido e como diferenciar compras de transferências internas, rebalanceamento ou atividade artificial.

10. **Como identificar farming de seguidores sem depender somente de hold curto?** Quais características seriam observáveis antes da nossa entrada, e quais só aparecem depois? Como validar o classificador sem usar informação futura?

11. **Como provar que o grafo melhora o resultado?** Proponha uma comparação entre estratégia simples, seleção de carteiras e seleção acrescida de grafo, mantendo os mesmos custos e condições de execução.

---

## Rodada 3 — Entrada, saída e resultado por operação

**Objetivo:** definir uma operação completa e mensurável.

12. **Descreva uma única estratégia inicial de ponta a ponta:** condições de elegibilidade, sinal, entrada, tamanho, saída, invalidação e reentrada. Separe regras necessárias de filtros apenas experimentais.

13. **Como decidir que já chegamos tarde demais?** Qual medida relaciona deslocamento de preço, liquidez, atraso e retorno esperado restante? Como calibrá-la?

14. **Como comparar políticas de saída?** Inclua venda do alvo, venda do cluster, trailing stop, realização parcial e limite de tempo. Como evitar escolher retrospectivamente a política que melhor explica os vencedores?

15. **O que fazer quando a saída desejada não executa?** Defina a política para liquidez insuficiente, transações revertidas, preço desatualizado e desaparecimento da pool. Quais perdas precisam aparecer na simulação?

16. **Monte um exemplo numérico completo de uma operação vencedora e uma perdedora.** Inclua preços executáveis, impacto da nossa ordem, taxas, tips, tentativas que falharam e resultado em SOL e em moeda de referência. Identifique todas as premissas.

---

## Rodada 4 — Validação e evidência

**Objetivo:** impedir que um backtest bonito seja confundido com vantagem real.

17. **Qual dataset mínimo precisamos coletar para reconstruir decisões sem olhar o futuro?** Especifique eventos, estados de pools, horários de observação, resolução de ALTs e dados históricos das carteiras.

18. **Como desenhar a avaliação fora da amostra?** Separe descoberta, calibração e teste futuro; trate sobreposição entre carteiras, tokens e períodos, além do risco de testar muitos filtros até algum parecer lucrativo.

19. **Como estimar a quantidade de evidência necessária?** Considere operações correlacionadas, retornos extremos e lucro concentrado em poucos tokens. Explique por que uma semana positiva pode ou não ser informativa.

20. **Como testar a robustez do resultado?** Inclua maiores custos, mais atraso, retirada dos melhores trades, diferentes regimes de mercado e simulações conservadoras de preenchimento.

21. **Quais critérios objetivos permitiriam avançar de shadow mode para uma experiência pequena com capital real?** Como medir a diferença entre resultado simulado e executado, e quando interromper?

---

## Rodada 5 — Banca, risco e capacidade

**Objetivo:** dimensionar a exposição sem pressupor um retorno conhecido.

22. **Qual política de sizing você recomenda enquanto a vantagem ainda é incerta?** Compare limites simples com Kelly fracionado e explique quando os dados seriam suficientes para justificar maior complexidade.

23. **Quais limites precisam existir além do tamanho por trade?** Considere exposição por token, cluster, narrativa, pool e total da carteira. Como lidar com posições que parecem diferentes, mas perdem juntas?

24. **Como separar limite de gasto, limite de exposição e limite de perda?** Quais podem ser impostos on-chain sem confiar em preços externos, e quais dependem de marcação e decisões off-chain?

25. **Como estimar a capacidade financeira da estratégia?** Defina como aumentar o tamanho experimentalmente, medir a deterioração da execução e identificar quando capital adicional deixa de melhorar o lucro.

26. **Quais critérios acionariam redução, pausa e retomada?** Diferencie perda normal da estratégia, mudança de regime, falha de dados e defeito operacional. Como evitar pausar depois das perdas e voltar apenas depois da recuperação?

---

## Rodada 6 — Arquitetura, dados e execução

**Objetivo:** encontrar a menor arquitetura que permita testar a estratégia corretamente.

27. **Qual é o menor sistema completo para validar essa estratégia?** Defina componentes, responsabilidades, entradas, saídas e persistência. Justifique cada banco, cache ou serviço proposto.

28. **Qual orçamento de latência a tese realmente tolera?** Separe observação, decodificação, decisão, montagem, envio e inclusão. Quais etapas precisam de otimização e quais podem esperar por evidência?

29. **Como o sistema mantém consistência após falhas?** Explique reconexão do stream, eventos duplicados ou revertidos, transação enviada sem confirmação e reinício com posições abertas.

30. **Como escolher RPC, stream e canal de envio?** Apresente capacidades necessárias, alternativas atuais com fontes e um orçamento por cenário de consumo. Diferencie acesso ao histórico, observação ao vivo e envio.

---

## Rodada 7 — Proteções on-chain e revisão das propostas anteriores

**Objetivo:** esclarecer o que o programa realmente consegue garantir.

31. **Como seria o ciclo completo de custódia?** Inclua inicialização, compra, venda parcial, venda total, pausa, revogação da chave quente, recuperação e saque dos ativos pela carteira fria.

32. **Reavalie o conflito de permissões do seu SessionVault:** a sessão precisa ser gravável para atualizar gasto, mas o exemplo rejeita sua presença gravável nas contas da CPI. Como corrigir isso considerando a unificação de privilégios de contas duplicadas?

33. **Reavalie a alegação de que uma VPS comprometida não consegue drenar o capital.** Se o atacante pode escolher token, pool, payload e mínimo de recebimento, quais perdas econômicas ainda consegue provocar? Que controles restringiriam isso e quais limites permaneceriam?

34. **Como integrar PositionGuard e SessionVault sem controles contraditórios?** Explique também o efeito de contas graváveis compartilhadas no paralelismo e o orçamento agregado de múltiplas sessões.

35. **Quais invariantes e testes devem demonstrar que as proteções funcionam?** Inclua autorização, destinos permitidos, limites, fechamento/reentrada, vendas parciais e recuperação. Diferencie garantias técnicas de riscos de mercado que permanecem.

---

## Rodada 8 — Viabilidade econômica e sequência de execução

**Objetivo:** converter respostas em uma decisão de investimento de tempo e dinheiro.

36. **Qual modelo econômico devemos usar antes de falar em retorno mensal?** Relacione banca, frequência, giro, ganho líquido por operação, perdas extremas e infraestrutura. Faça análise de sensibilidade em vez de escolher uma taxa otimista.

37. **Sob quais condições o Maelstrom poderia acumular patrimônio relevante somente com operação própria?** Explicite capital inicial, aportes, horizonte, retiradas, custos e capacidade. Diferencie possibilidade matemática de evidência sobre probabilidade.

38. **Você anteriormente afirmou tanto um teto para copy trading quanto uma saída multi-regime para esse teto. Como reconcilia essas posições?** O que precisaria ser demonstrado para cada novo regime, sem presumir que a vantagem será transferida?

39. **Qual diferencial seria difícil de copiar se o sistema funcionar?** Dados próprios, qualificação das carteiras, grafo, execução ou outro? Como tornar esse diferencial mensurável?

40. **Com tudo o que foi respondido, qual seria a ordem de execução por dependências?** Para cada etapa, indique entrega, custo estimado, evidência exigida para avançar e condição de interrupção. Termine listando o que ainda não sabemos.

---

## Fechamento obrigatório de cada rodada

Resuma em quatro listas:
1. **Recomendação principal.**
2. **Evidências disponíveis.**
3. **Hipóteses a testar.**
4. **Decisões que dependem do fundador.**

Aponte contradições com suas respostas anteriores e diga quais perguntas seguintes precisam mudar.

As respostas serão insumos de planejamento; recomendações não se tornam automaticamente decisões aprovadas. Evidência externa e resultados de experimentos continuarão necessários.

## Origem

Questionário elaborado pelo assistente a pedido do fundador na sessão de 2026-12-07, com base nas pendências documentadas do Maelstrom e na primeira conversa com Maximus. Não contém respostas do Maximus nem decisões técnicas novas do fundador.
