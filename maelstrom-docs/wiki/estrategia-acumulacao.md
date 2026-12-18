---
titulo: "Estratégia de Acumulação"
tipo: wiki
status: draft
atualizado: 2026-12-14
decisoes: []
supersede: []
---

# Estratégia de Acumulação

A hipótese estratégica é acompanhar acumulação de carteiras qualificadas, ponderando vínculos e incerteza de independência, com entradas filtradas e saídas próprias.

**Hub:** conecta a tese de sinal aos dados, risco e validação.

## Evolução da conversa
1. Seguir criadores e insiders pelo financiamento, com a venda do cluster como alerta de saída.
2. Evitar copiar uma carteira isolada; buscar confluência e liquidez pós-migração.
3. Detectar acumulação distribuída ao longo do tempo, incluindo a hipótese de compras fracionadas e Jupiter DCA, para reduzir a dependência de disputar um único slot.

Essas são etapas do raciocínio de Maximus. O fundador confirmou o produto orientado por acumulação, mas não aprovou um algoritmo específico nem aposentou formalmente cada hipótese anterior.

## Sinal histórico de confluência
Observar duas ou mais carteiras qualificadas acumulando o mesmo ativo em uma janela de 15–60 minutos. O grafo tenta excluir confluência artificial entre carteiras relacionadas. O histórico e o comportamento posterior ajudam a distinguir compra sustentada de isca para seguidores.

Números de carteiras e duração da janela são sugestões da fonte. Ausência de vínculo observado não comprova independência: essa incerteza precisa acompanhar a avaliação do sinal.

## Universo ainda aberto
A primeira conversa menciona lançamentos e entradas antes da migração; depois recomenda pós-migração, com liquidez de US$ 50 mil–100 mil ou superior, e ainda naquela conversa amplia para mid-caps conforme a banca cresce. As rodadas posteriores contestam essa escada automática. Não há decisão selada definindo qual mercado inaugura o sistema.

Operar somente pools WSOL e operar a curva inicial do Pump.fun têm consequências distintas para dados, execução e custódia. Essa escolha deve anteceder a implementação do primeiro caminho completo.

## Proposta da Rodada 1 e ressalvas
Maximus passou a recomendar memecoins pós-migração mais líquidas e estabelecidas (sub-recorte B), comparadas a pós-migração recente sobrevivente (A), deixando pré-migração fora da V1 proposta. Reconheceu também a complexidade prematura da escada microcap/midcap/LP. São recomendações novas, não decisões seladas.

A revisão do segundo cérebro considera B um candidato razoável para investigação, mas pede definições de A/B aplicáveis em cada instante histórico, sem selecionar hoje os ativos que sobreviveram depois. Liquidez atual não garante execução de saída futura.

Os candidatos a variáveis agora incluem deslocamento de preço desde o alvo, fração do tamanho histórico, crowding de seguidores e distribuição dos grandes detentores. A contribuição de cada variável e a conveniência de gates obrigatórios precisam ser medidas; não há prova de que menor drift sempre prevê melhor resultado.

“Carteiras provadas independentes” na Rodada 1 excede o que o grafo demonstra. Usar ausência de vínculo identificado, com cobertura e confiança, não identidade independente comprovada. A hipótese de que compradores de uma segunda onda financiarão a saída permanece hipótese, não fluxo futuro garantido.

O próprio Maximus retirou a ideia de Jupiter DCA como vantagem simples por ser informação pública monitorável. O funcionamento atual do produto Jupiter e as alegações de exploração não foram conferidos nesta revisão; isso não demonstra que qualquer sinal público seja inútil por definição.

## Desenvolvimento nas Rodadas 2–4
A corrigenda da Rodada 1 reformula H1 como vantagem copiável condicionada ao evento, com H1b de habilidade histórica subordinada. H2 trata execução e H3 fidelidade/robustez live. O próximo candidato concreto é [AFLC/A0](sinal-aflc.md): compras repetidas com crescimento líquido de posição observável. Não depende obrigatoriamente de várias carteiras independentes, ao contrário da primeira sugestão de confluência.

Comparações propostas: B0 mercado, B1 seleção de carteiras, B1b seleção+acumulação sem grafo, Candidato com grafo. A expansão de parâmetros e camadas deve ser justificada por benefício incremental, mantendo políticas e limites comparáveis. Nem A0, universo A/B ou família de saída P1 foram aprovados pelo fundador.

## Fase 0 aprovada — PumpSwap

Em 2026-12-08, o fundador aprovou investigar o PumpSwap AMM como primeiro programa da Fase 0 (D-003). A investigação inclui todas as pools elegíveis point-in-time, condicionada à verificação da coleta e da reconstrução do estado. **Não é a escolha comercial definitiva nem autoriza implementar o bot.**

O [plano da Fase 0](../plans/2026-12-08-fase-0-pumpswap.md) começa por uma sonda gratuita, somente leitura, antes de coleta longa ou contratação. Se a cobertura não for demonstrável, a etapa para. A escolha do PumpSwap não resolve sozinha a qualidade do sinal nem a rentabilidade.

## Como avaliar a tese
Comparar o resultado líquido obtido pelo seguidor, com atraso e capacidade reais, ao comportamento do alvo. Detectar uma grande compra não comprova que ainda há pressão futura compradora; sinais visíveis podem ser manipulados ou já estar precificados.

## Teste parcial em minutos — 2026-12-14

A [análise W02–W08](../raw/processed/2026-12-14-accumulation-partial-audit.md) encontrou A0 com medianas superiores às de B0/B1/FLOW nas sete janelas, mas perdas de cauda e cenários de portfólio negativos. Isso sugere informação relativa no padrão, sem comprovar rentabilidade absoluta ou contribuição do grafo. O teste usa apenas swaps PumpSwap e não reconcilia transferências/posse econômica completas.

O fundador decidiu usar os sete conjuntos disponíveis e não retomar a campanha (D-006). A pesquisa permanece sem capital; essa decisão de escopo não transforma a campanha parcial nas 12 janelas originalmente previstas.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 15–26, 1161–1189 e 1205–1211. Propostas ainda não calibradas ou verificadas externamente.
- [Rodada 1 recebida](../raw/processed/2026-12-07-maximus-rodada-1.md), correções e respostas 1–3; [devolutiva do assistente](../plans/2026-12-07-devolutiva-rodada-1-maximus.md). Nenhuma definição nova de universo foi aprovada pelo fundador.
- [Corrigenda da Rodada 1 — síntese](../raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md); [Rodada 2 — síntese](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md); [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md). A diferença entre proposta atual e origem não é supersessão de decisão selada.
- [Aprovação do PumpSwap na Fase 0](../log.md#fase-0-e-pumpswap); [D-003](../DECISIONS.md); [plano](../plans/2026-12-08-fase-0-pumpswap.md).

## Páginas relacionadas
- [Funding Graph](funding-graph.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Ingestão de Dados Solana](ingestao-dados-solana.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
- [AFLC — Sinal Candidato de Acumulação](sinal-aflc.md)
