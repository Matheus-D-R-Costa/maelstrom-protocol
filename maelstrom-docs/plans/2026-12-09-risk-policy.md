# Política de Risco Inicial — D-005

**Status:** selada pelo fundador em 2026-12-09. Não autoriza capital, transação, shadow ou gasto. Define os limites mínimos que qualquer teste futuro deve respeitar.

## Princípios

- O risco máximo de uma posição é o **notional inteiro**. Stop-loss em AMM não garante execução no preço do gatilho; rugs, drenagem e falhas podem levar a posição a zero.
- A maior parte do capital fica em custódia fria; a carteira quente contém apenas o valor máximo aceito de perda.
- Nunca colocar todo o capital em uma operação, pool, token ou cluster.
- O grafo é sinal/qualificação, não proteção. Ele não entra antes de A0/FLOW demonstrar valor.

## Limites aprovados

| Item | Regra |
|---|---|
| Capital de pesquisa | R$ 0; somente leitura |
| Teste de fumaça | R$ 100 na carteira quente, **1 trade de R$ 40–50** e parar |
| Banca operacional mínima | R$ 500, somente se campanha, shadow e custos justificarem |
| Tamanho por trade no piloto | R$ 50 fixo = 10% da banca de R$ 500 |
| Exposição simultânea | máximo de **3 posições / 30%** da banca |
| Reserva de caixa | mínimo **70%** livre; SOL separado para taxas, retries e saídas |
| Perda diária | R$ 50 (10% da banca de R$ 500) |
| Hard kill-switch | R$ 100 acumulados (20% da banca de R$ 500; teto D-004) |
| Risco por trade | 100% do notional; nunca presumir stop como limite |
| Profundidade | `q ≤ 1%` da profundidade executável da pool; calibrar antes |
| Moeda | SOL para o edge primário; reportar USD/BRL sem escolher a melhor depois |

Para o teste de fumaça de R$ 100, `K_max = 1`: uma posição de R$ 40–50 ocupa 40–50% da banca. Isso é exceção de validação técnica, não política operacional. O teste serve para assinatura, envio, `min_out`, reconciliação e live-to-sim, não para medir rentabilidade.

## Saídas

- Pesquisa atual: saída fixa em 5 min, a mesma da campanha de minutos.
- Produção candidata: trailing + limite de tempo + invalidação por liquidez/cluster; take-profit alto é gatilho secundário, nunca a única proteção.
- Fatiamento/parciais não são adequados ao teste de fumaça por causa do custo fixo.
- `min_out` reduz o mínimo aceito, mas pode fazer a venda reverter. Não garante execução.

## Kill-switch

Parada técnica imediata, independente de PnL, em:

- erro de reconciliação por assinatura;
- tentativa de ordem duplicada;
- falha de stream/ALT ou lacuna acima do teto;
- pico anômalo de `CONFIRMED_FAILED`.

Parada financeira:

- bloquear novas entradas ao atingir **R$ 50** de perda diária;
- encerrar o piloto ao atingir **R$ 100** acumulados;
- bloquear novas entradas não cancela posições abertas; a saída precisa de regra e liquidez próprias.

## O que precisa existir antes de produção

1. Evidência fora da amostra e shadow sem divergência crítica.
2. Carteira fria + carteira quente limitada ao valor aceito de perda.
3. `SessionVault` corrigido, com caminho completo de venda e limites de gasto.
4. `PositionGuard` compilado, testado e auditado; validação de mint não é garantia econômica.
5. Kill-switch, limite diário e reconciliação testados.
6. Contabilidade de posições, resíduos, taxas e PnL.
7. Aprovação explícita do fundador para cada envio real.

## Limitações

- A reserva prospectiva de perda foi implementada somente como [cenário candidato](2026-12-09-portfolio-scenarios.md). Ela inclui notional aberto e custos pendentes antes de aceitar uma compra. Não altera D-005 sem decisão explícita.
- A banca mínima de R$500 é política aprovada; a [auditoria local de fees](../raw/processed/2026-12-09-gap-cost-risk-adjustments.md) não comprova um piso econômico universal de R$500 nem a inviabilidade universal de R$10/trade.

- **Gatilho não equivale a teto garantido:** três posições de R$50 podem perder R$150 simultaneamente. O hard kill de R$100 pode ser ultrapassado antes da reação. D-005 não foi alterada; essa incompatibilidade é pendência de decisão antes de produção. Ver [cenários](2026-12-09-portfolio-scenarios.md).

- R$ 100 é teto de perda, não capital autorizado.
- R$ 500 é piso de planejamento, não verba comprometida.
- Os limites de R$ 50/dia e R$ 100 totais são política inicial; podem ser revistos com evidência, não no meio de um piloto.
- O teste de fumaça não prova rentabilidade nem estatística.
- A proteção reduz o capital exposto; não elimina perda do capital alocado.

## Fonte

- [D-004](../DECISIONS.md) e confirmação do fundador em 2026-12-09.
- Resposta da Rodada 7 do Maximus: [síntese](../raw/processed/2026-12-09-maximus-rodada-7-sintese.md).
- [Gestão de Risco](../wiki/gestao-risco.md), [SessionVault](../wiki/session-vault.md), [PositionGuard](../wiki/position-guard.md) e [Saídas e Desrisco](../wiki/saidas-desrisco.md).
