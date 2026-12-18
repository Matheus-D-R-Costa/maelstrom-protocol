---
titulo: "Seleção de Carteiras e Anti-Farming"
tipo: wiki
status: draft
atualizado: 2026-12-18
decisoes: []
supersede: []
---

# Seleção de Carteiras e Anti-Farming

A watchlist proposta deve selecionar carteiras por histórico reproduzível e penalizar padrões que transformam seguidores em liquidez de saída.

**Hub:** conecta a qualidade do alvo à evidência de lucro do seguidor.

## Qualificação proposta
Avaliar PnL realizado, taxa de acerto, tempo de retenção e origem dos trades em janelas móveis de 7–30 dias. Um único vencedor não qualifica uma carteira. Separar master wallets de copiadores exige observar a sequência de eventos, além do resultado financeiro.

O PnL do alvo não é o PnL do Maelstrom: preço de execução, taxas, tamanho e momento são diferentes. Transferências e posições não encerradas precisam de tratamento explícito; há agora uma [proposta contábil](contabilidade-posicoes.md), ainda não implementada ou aprovada.

## Anti-farming
A hipótese adversarial é que uma carteira compra, atrai copiadores e vende contra eles. A fonte propõe rejeitar alvos com hold médio inferior a 2–3 minutos, concentração de bundles no lançamento e recorrência de venda logo após a chegada de seguidores.

Hold curto pode ser sinal de estratégia incompatível com nossa latência, mas não comprova farming. O score de toxicidade e a identificação de seguidores permanecem por especificar. Blacklist automática é proposta, não comportamento implementado.

## Rotação da watchlist
Maximus sugere reavaliação diária, descoberta de carteiras em vencedores recentes e promoção primeiro para shadow mode, depois para capital real após sete dias positivos. Esse critério temporal sozinho não demonstra robustez estatística.

Descobrir alvos a partir dos vencedores gera viés de seleção. A validação deve separar descoberta de avaliação futura e incluir carteiras/ativos malsucedidos; isso é uma exigência de evidência proposta nesta ingestão, não decisão selada de algoritmo.

## Revisão da persistência de habilidade
Na Rodada 1, Maximus propôs selecionar carteiras por um período e exigir que o PnL futuro delas supere um baseline antes de continuar. A revisão do assistente aceita esse experimento para testar aquela seleção, mas contesta torná-lo condição necessária de todo o Maelstrom.

A unidade de oportunidade pode ser um evento de acumulação sob condições específicas, mesmo quando o resultado agregado da carteira não é positivo. O teste relevante deve comparar o resultado copiável desses eventos com baselines apropriados, sem presumir que essa alternativa funcionará. Resultado inconclusivo ou falha de uma seleção não são prova de inviabilidade de todas as outras.

Qualquer métrica histórica deve excluir informação ainda desconhecida no instante de seleção, inclusive lucros futuros de posições então abertas. A Rodada 1 também reconhece que hold de 2–3 minutos e outros thresholds anteriores são parâmetros livres, não regras ótimas conhecidas.

## Descoberta contínua e incompatibilidade — proposta atual
Na Rodada 2, `C(t)` passa a ser uma população construída por atividade em `U(t)` após burn-in, com mínimos de compras/tokens e histórico delimitado. Perdas não removem a carteira da base; inatividade altera elegibilidade de novos sinais, não apaga o histórico. Burners excluídas e dados fora do recorte devem aparecer como cobertura incompleta.

A atribuição do operador precisa resolver contas/autoridades e intermediários. Fee payer isolado e owner aparente de uma conta não devem ser confundidos com identidade econômica comprovada em qualquer rota ou programa.

Farming intencional e incompatibilidade com nosso horizonte são conceitos distintos. A avaliação pode testar um score operacional de reversão rápida, sem afirmar intenção. Blacklist ou redução de mão por hold/quick-dump são hipóteses, não fatos determinísticos sobre a carteira.

O assistente contestou a regra de que rejeitados lucrativos refutam o filtro. Maximus aceitou na Rodada 3: avaliar portfólios com/sem filtro, mesmo capital, fila, exposição e execução. Sinais rejeitados permanecem diagnóstico de custo de oportunidade, não prova isolada.

## Diagnóstico point-in-time W02–W08 (2026-12-14)
O [diagnóstico offline de perfis de carteira e pools](../raw/processed/2026-12-14-wallet-profile-audit.md) sobre 672 sinais A0 (`471` carteiras) expôs três padrões relevantes para revisão de seleção:
- **Poluição por *spray bots* no warmup simples:** 10 carteiras multi-pool geraram 24,9% dos sinais (mediana de 8–128 pools pré-sinal) com resultados negativos/nulos; carteiras observadas em ≥3 pools pré-sinal tiveram mediana negativa em todas as faixas, contra +3,12% nas focadas em 1–2 pools.
- **Rugs em carteiras descartáveis:** 0/672 sinais vieram do `creator`/`coin_creator` local e as 47 perdas severas (≤−50%) espalharam-se por 46 carteiras distintas (42,6% concentradas em pools criadas na janela de 20 min; 30,4% de `last_known` em pools `< 50 SOL`). Blacklist por endereço não alcança carteiras de uso único.
- **Hold curto não é filtro óbvio:** carteiras com flip pré-sinal `< 15 s` tiveram 91% de venda pós-entrada e 10,4% de perdas severas, mas mediana positiva (+2,78%).

Esses cortes são exploratórios em `W02–W08` e não constituem filtros validados; qualquer regra exige teste fora da amostra em dados novos.

## Candidatas e copy de saídas — 2026-12-18

O fundador apresentou três carteiras, incluindo uma captura do GMGN com PnL realizado de sete dias positivo para `2Mpbv…7Fuzv`, e pediu que riscos de rug e de tokens fossem considerados. O [registro exploratório](../raw/processed/2026-12-18-carteiras-candidatas-copy.md) encontrou a primeira em duas janelas locais com vendas fracionadas; as outras duas não apareceram no recorte. Ausência no recorte não prova inatividade. Os números da captura não foram reconciliados independentemente.

A seleção testada antes usava atividade no warmup, não histórico lucrativo point-in-time; e a saída fixa em cinco minutos não representa acompanhamento proporcional das vendas do alvo. Uma análise retrospectiva de dois episódios sugere sensibilidade à saída após a primeira venda, mas depende de `slot+1` otimista, omite custos e não demonstra copiabilidade. Selecionar este endereço por uma captura vencedora e testar seus mesmos ganhos seria vazamento de informação.

O fundador posteriormente pediu restabelecer o encerramento formal (D-009) e restringir a análise a uma [triagem kill-fast](../plans/2026-12-18-copy-carteiras-candidatas.md) gratuita. O plano draft exige primeiro perfil copiável e fonte gratuita; o teste futuro usa atrasos +3/+5/+10 s, custos e controles. Grafo fica fora desta fase. O Gate 1 foi executado em 2026-12-18 com 11 chamadas públicas sem 429 e terminou **INCONCLUSIVO**: a primeira candidata só ofereceu ~11 dias recuperáveis, o universo tem apenas três endereços escolhidos após destaque e não há transferências/liquidez para medir hold e impacto; Gate 2 não foi executado. Ver [relatório](../raw/processed/2026-12-18-gate1-report.md).

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 17–19, 1167–1181, 1209–1211 e 1241–1246.
- [Rodada 1 recebida](../raw/processed/2026-12-07-maximus-rodada-1.md), correções e H1; [devolutiva do assistente](../plans/2026-12-07-devolutiva-rodada-1-maximus.md), itens 4–6. Propostas ainda sem parâmetros ou algoritmo aprovados.
- [Corrigenda da Rodada 1 — síntese](../raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md), H1b; [Rodada 2 — síntese](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md), respostas 6/7/10; [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md), correção dos filtros; [revisões do assistente](../plans/2026-12-07-revisoes-rodadas-2-a-4.md).
- [Diagnóstico point-in-time de perfis de carteira e pools](../raw/processed/2026-12-14-wallet-profile-audit.md) e [dados JSON](../raw/processed/2026-12-14-wallet-profile-audit.json).
- [Candidatas fornecidas pelo fundador e captura GMGN](../raw/processed/2026-12-18-carteiras-candidatas-copy.md) · [protocolo de copy](../plans/2026-12-18-copy-carteiras-candidatas.md).

## Páginas relacionadas
- [Funding Graph](funding-graph.md)
- [Estratégia de Acumulação](estrategia-acumulacao.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
- [AFLC — Sinal Candidato de Acumulação](sinal-aflc.md)
