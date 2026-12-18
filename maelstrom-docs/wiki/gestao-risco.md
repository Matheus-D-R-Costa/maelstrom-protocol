---
titulo: "Gestão de Risco"
tipo: wiki
status: draft
atualizado: 2026-12-09
decisoes: [D-001, D-005]
supersede: []
---

# Gestão de Risco

A gestão de risco deve limitar exposição e capacidade de execução, distinguindo claramente gasto, perda e liquidez disponível.

**Hub:** D-001 inclui gestão de risco no produto; as regras numéricas abaixo continuam propostas.

## Dimensionamento sugerido
Na primeira conversa, Maximus propôs usar o menor valor entre um quarto de Kelly e 1%–1,5% da liquidez real da pool, com histórico de 30 dias para a carteira-alvo. Antes disso, cita entradas de 0,25–1 SOL e 2%–5% da banca, além de uma escada posterior de tamanhos por regime. São sugestões históricas, não política vigente aprovada.

Esses intervalos não são parâmetros aprovados nem necessariamente equivalentes entre si. A fórmula de Kelly, estimadores de probabilidade/payoff, unidade de liquidez, tratamento de amostra pequena e limites agregados de exposição não estão especificados. Não há cálculo implementado.

## Candidatos e limites ainda abertos
Na Rodada 3, Maximus retira Kelly como ponto de partida e propõe `q = min(q_base, alpha_cap × capital_disponível, beta_liq × D_exec)`, com mínimo econômico, capital reservado e Kmax incluindo posições/ordens comprometidas. Unidades de D_exec, moeda, caixa para fees e limites agregados precisam ser fixados; nenhum coeficiente foi escolhido.

Na Rodada 4, propõe controles mínimos antes de piloto, pausa por perda/drawdown e segregação de resíduos. Bloquear novas entradas e gerenciar saídas abertas são operações diferentes. Write-off não restaura caixa e um gasto por janela não vira limite de perda porque o programa recebeu esse nome.

A Rodada 5 trouxe propostas de sizing simples, limites agregados, separação gasto/exposição/perda, capacidade e retomada. Elas ainda precisam ser reconciliadas com as decisões financeiras atuais.

## Limites financeiros aprovados para a Fase 0

Em 2026-12-08, D-004 fixou: **R$ 100 de perda máxima aceita** num eventual teste técnico futuro, **sem autorização para gastar agora**; **R$ 500 como referência**, não verba comprometida; coleta em OCI free/VPS barata; aportes adicionais somente com evidência. Não há banca real em operação nesta fase.

Isso não define `q_min`, tamanho por trade, perda diária, drawdown de piloto, `K_max` ou um “mínimo viável” universal. Esses valores dependem de custos, profundidade, frequência e resultados medidos. Mesmo que os R$ 100 sejam aceitos como perda, seu uso exige viabilidade técnica e aprovação explícita de cada envio real no futuro.


## Política inicial D-005 — 2026-12-09

O fundador selou uma política mínima para qualquer teste futuro:

- **R$ 100** = orçamento de teste de fumaça, com **1 trade de R$ 40–50**, não banca operacional; não autoriza gasto.
- **R$ 500** = piso de planejamento para banca operacional, não verba comprometida.
- No piloto: R$ 50 fixo por trade (10%), máximo **3 posições/30%** simultâneas, **70% de reserva**, perda diária de **R$ 50** e hard kill-switch de **R$ 100** acumulados.
- O risco por trade é o **notional inteiro**; stop não é tratado como garantia.
- Exposição limitada também pela liquidez (`q ≤ 1%` da profundidade executável).

A política completa, com o que precisa existir antes de produção, está em [Política de Risco D-005](../plans/2026-12-09-risk-policy.md). A [política de saída](../plans/2026-12-09-exit-policy.md) continua draft e não foi aprovada por D-005.

**Gatilho não é garantia de perda máxima:** Kmax de três posições de R$50 permite R$150 de perda conjunta, antes de taxas. O hard kill em R$100 bloqueia novas entradas quando observado, mas não desfaz uma perda já ocorrida. Os [cenários de portfólio](../plans/2026-12-09-portfolio-scenarios.md) reproduzem esse caso. Os limites selados foram preservados; é pendência a resolver antes de produção.

O simulador possui agora um **cenário candidato** que reserva, antes da entrada, toda a perda potencial das posições abertas e os custos pendentes. Só admite nova posição se a perda projetada continuar dentro de R$100. Com posição de R$50 e custos positivos, isso pode permitir apenas uma posição inicialmente, mesmo que Kmax seja três. Essa regra não foi selada nem implementada em produção; ver [comparação e limites](../raw/processed/2026-12-09-gap-cost-risk-adjustments.md).

## Controles diferentes
| Controle | O que limita | O que não comprova |
|---|---|---|
| Gasto máximo por trade | Saída líquida de WSOL naquela compra | Perda máxima futura da posição |
| Gasto por janela | Soma de compras dentro da janela de slots | Drawdown diário ou orçamento vitalício |
| Recebimento mínimo | Resultado mínimo aceito pelo swap | Que a ordem encontrará liquidez e executará |
| Posição por mint | Nova compra enquanto o marcador existe | Exposição agregada a ativos correlacionados |
| Pausa por regime/resultado | Novas entradas segundo critérios off-chain | Liquidação automática das posições abertas |

## Divergência material na fonte
A proposta final afirma que o SessionVault trava perda diária e corta acesso após cinco stops. O código apresentado contabiliza WSOL gasto por janela; não mede preço, PnL, número de stops nem perda diária. Essa capacidade exige outro desenho e não pode ser atribuída ao exemplo existente.

Uma chave quente comprometida ainda pode provocar compras ruins dentro dos limites, inclusive de ativos cujo preço pode cair a zero. Separar custódia não elimina perda econômica; o orçamento se renova conforme as janelas.

## Pausas propostas
A fonte sugere reduzir tamanho para 20% ou pausar quando o volume DEX ficar abaixo da média móvel de 30 dias, ou após cinco dias de resultado negativo em shadow mode. Métrica de resultado, fonte de volume, janela e retomada ainda estão abertas. O texto original chama essa métrica de “win rate negativo”, formulação que precisa ser definida antes de virar código.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 565–567, 810–844, 1127–1136, 1217–1237 e 1243–1246; [D-001](../DECISIONS.md). A comparação entre gasto e perda é análise documental desta ingestão.
- [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md), sizing/caixa; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), controles/piloto; [retomada e revisões](../plans/2026-12-07-revisoes-rodadas-2-a-4.md).
- [Aprovação da Fase 0 e limites de capital](../log.md#fase-0-e-pumpswap) · [D-004](../DECISIONS.md) · [D-005](../DECISIONS.md) · [Política de Risco](../plans/2026-12-09-risk-policy.md).

## Páginas relacionadas
- [Execução e Liquidez](execucao-liquidez.md)
- [Saídas e Desrisco](saidas-desrisco.md)
- [SessionVault](session-vault.md)
- [PositionGuard](position-guard.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Contabilidade de Posições e Resíduos](contabilidade-posicoes.md)
- [Ciclo de Vida e Reconciliação de Ordens](ciclo-vida-ordens.md)
