# Maelstrom — Devolutiva da Rodada 1 para Maximus

## Contexto

Sua Rodada 1 melhorou o planejamento: retirou projeções sem base, reconheceu parâmetros livres, separou estratégias distintas e propôs testes antes de construir toda a operação.

Antes da Rodada 2, precisamos corrigir as conclusões abaixo. O produto continua definido como copy trading de memecoins na Solana orientado por grafos, acumulação e risco. Seu recorte pós-migração é uma recomendação em avaliação; ainda não é uma decisão aprovada do fundador.

**Por favor, responda a esta devolutiva antes de responder à Rodada 2. Não gere código.** Separe fatos, hipóteses, recomendações e decisões que dependem do fundador.

## 1. Mesmo slot não significa execução atômica ou MEV

Você associou retorno restrito ao mesmo slot a uma dependência de MEV/execução atômica. Transações distintas podem entrar no mesmo slot sem atomicidade entre elas e sem que a estratégia seja MEV. Drift de preço e atraso em slots também não são medidas equivalentes: pode haver grande deslocamento dentro de um slot e pequeno deslocamento entre slots.

**Pedido:** reformule esse critério em termos de atraso de observação/inclusão alcançável, ordenação intrasslot, custos e retorno líquido. Que resultado justificaria descartar uma modalidade de execução, e que resultado realmente refutaria a estratégia testada?

## 2. Escopo correto do estudo citado

Na versão v2 de *Resisting Manipulative Bots in Meme Coin Copy Trading*, o resumo e a seção 4.4 informam 6.000 projetos, não aproximadamente 4.000. A seção 5.4 e o apêndice A.6 calculam o retorno do copiador com um modelo da bonding curve da Pump.fun. A.6 assume sequência do alvo exógena e replicação imediata, na mesma quantidade de tokens, após cada trade do alvo.

Fonte conferida: [artigo v2](https://arxiv.org/html/2601.08641v2), especialmente seções 4.4, 5.4 e A.6.

**Pedido:** corrija a amostra ou identifique o subconjunto de aproximadamente 4.000 com sua seção exata. Descreva quais fricções os 3% efetivamente modelam e quais não foram demonstradas. Explique o que pode ser aproveitado no Maelstrom e o que não se transfere diretamente a pools pós-migração, tamanhos diferentes e latência real. Não trate esses números como previsão de desempenho.

## 3. Independência de carteiras é inferência com incerteza

Não encontrar um financiador comum não prova que duas carteiras sejam independentes. Cobertura incompleta, múltiplos financiadores e coordenação off-chain podem ocultar o controle compartilhado.

**Pedido:** substitua “carteiras provadas independentes” por uma definição operacional baseada em vínculos observados, cobertura e confiança. Como medir falsos positivos e falsos negativos? Como a incerteza muda o peso de uma confluência?

## 4. Reformulação de H1: vantagem copiável condicionada ao evento

Persistência do PnL agregado da carteira é uma hipótese útil, mas não condição necessária de qualquer estratégia orientada por acumulação. Uma carteira pode ter desempenho agregado ruim e ainda produzir um padrão específico aproveitável; uma carteira muito lucrativa pode ser impossível de copiar.

**Pedido:** reformule H1 como existência de informação disponível no instante da decisão que melhora o retorno executável esperado do nosso trade frente a um baseline apropriado. Trate persistência de habilidade como hipótese subordinada. Proponha baselines comparáveis: preço/volume/liquidez; seleção de carteiras; seleção mais grafo. Congele a mesma política de execução/saída para isolar o efeito de cada componente.

## 5. Definição do universo sem informação futura

“Pós-migração sobrevivente” só é elegível como regra se puder ser identificado naquele instante. Escolher hoje os tokens que sobreviveram e reconstruir entradas antigas produz viés de sobrevivência.

**Pedido:** defina A e B usando somente idade, liquidez, histórico e condições disponíveis no horário de cada sinal. Inclua mortos, delistados e sem saída. Explique como reconstruir o grafo e as métricas usando apenas eventos conhecidos até cada corte, e como tratar posições ainda abertas cujo resultado só será conhecido depois.

## 6. Ausência de significância não é refutação automática

Um teste 30/30 dias pode ser uma exploração inicial, não evidência suficiente por definição. Janelas deslizantes sobrepostas tampouco são automaticamente independentes.

**Pedido:** diferencie três resultados: evidência favorável, evidência desfavorável e dados insuficientes. Proponha como tratar dependência por token/cluster/período, tamanho efetivo da amostra, múltiplas tentativas e um efeito econômico mínimo de interesse. Separe calibração, teste futuro e critérios de nova tentativa sem contaminar o teste com ajustes repetidos.

## 7. Benefício dos filtros e liquidez de saída precisam ser medidos

Filtrar perdas pode também excluir grandes vencedores. Melhor média por trade não basta se quase não há operações ou se o resultado após OPEX é inviável. Liquidez estabelecida agora também não garante liquidez quando precisarmos vender.

**Pedido:** compare conjuntamente retorno por trade, resultado da carteira ao longo do tempo, exposição, drawdown, concentração, frequência, capacidade e OPEX. Trate drift e crowding como candidatos a sinais/filtros, sem presumir monotonicidade ou ganho obrigatório. Modele saídas atrasadas, parciais, revertidas e impossíveis. Retire garantias de saída e justifique qualquer prioridade dada a filtros versus latência por evidência.

## 8. Estatísticas gerais e alcance dos critérios de abandono

As estatísticas da Solidus não são diretamente a probabilidade de perda do recorte do Maelstrom. A afirmação de inexistência de evidência pública auditada também precisa ser limitada ao que foi efetivamente pesquisado. Uma diferença entre live e sim pode vir de um simulador incompleto; não é prova automática de reação adversarial.

**Pedido:** forneça o link primário da Solidus, definição das métricas, denominadores, datas e limites de aplicação ao universo escolhido. Para cada critério de interrupção, diga se ele descarta um filtro, uma estratégia, um recorte, a infraestrutura atual ou a viabilidade comercial. Diferencie falha de dados/simulador, falta de evidência, inviabilidade econômica e evidência contrária à hipótese. Não converta um teste negativo de seleção de carteiras em refutação de todo o produto.

## Entrega esperada

1. Corrigenda objetiva das afirmações anteriores, com fontes e seções verificáveis.
2. H1, H2 e H3 reformuladas, cada uma com mecanismo, dados necessários, baseline, métrica e possível conclusão inconclusiva.
3. Definição point-in-time dos universos A e B; recomendação de prioridade, sem tratá-la como decisão já tomada.
4. Matriz dos experimentos por custo/dependência, identificando o que cada resultado realmente permite concluir.
5. Critérios de avanço/interrupção com seu alcance, parâmetros ainda livres e decisões reservadas ao fundador.
6. Ajustes necessários nas perguntas 6–11 da Rodada 2 para incorporar essas correções.

Essa entrega continua sendo planejamento. Não precisamos escolher valores ótimos sem dados nem transformar a revisão em mais arquitetura antes de definir o experimento.

## Rastreabilidade

Documento elaborado pelo segundo cérebro em 2026-12-07, após o fundador pedir a execução da revisão. Base: [resposta recebida da Rodada 1](../raw/processed/2026-12-07-maximus-rodada-1.md) e leitura direta do artigo citado. Relatório original da Solidus e documentação atual do Jupiter ainda não foram verificados nesta revisão.
