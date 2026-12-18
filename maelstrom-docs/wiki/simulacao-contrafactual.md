---
titulo: "Simulação Contrafactual de Execução"
tipo: wiki
status: draft
atualizado: 2026-12-14
decisoes: []
supersede: []
---

# Simulação Contrafactual de Execução

Simular o output de uma pool e simular o mercado com nossa presença são problemas diferentes, com hipóteses que precisam aparecer no resultado.

**Hub:** conecta fidelidade técnica, capacidade e incerteza de execução.

## Fidelidade local por programa
O adaptador deve reproduzir o programa e a versão suportados: contas, reservas efetivamente negociáveis, taxas, arredondamento inteiro e instruções. Em liquidez concentrada, reconstruir ticks/bins relevantes; TVL nominal não representa capacidade. Pre/postTokenBalances são evidência importante, mas não garantem por si sós todo estado necessário de qualquer protocolo.

Testar swaps históricos reais demonstra fidelidade local dentro da amostra e do estado conhecido. Não demonstra que a mesma trajetória de terceiros persistiria se nossa ordem tivesse existido.

## Cenários propostos por Maximus
| Cenário | Hipótese | Limitação principal |
|---|---|---|
| S1 — impacto localizado | Entrada/saída com impacto local sobre trajetória histórica, presumindo reabsorção entre elas | Pode apagar impacto persistente; uso só em tamanho pequeno precisa de justificativa |
| S2 — propagação bruta | Estado paralelo após nossa ordem, reaplicando inputs históricos | Operações podem ficar inviáveis ou teriam sido decididas de outra forma |
| S3 — propagação filtrada | Verificar limites decodificáveis e descartar operações que violariam min-out/max-in | Ainda não reproduz decisões estratégicas, novas ordens ou arbitragem não observadas |

A divergência entre cenários é sensibilidade a hipóteses, **não intervalo garantido contendo o resultado real**. Ao descartar uma operação contrafactual, respeitar a atomicidade/transação e seus efeitos em contas: não simplesmente remover uma perna e manter efeitos incompatíveis. Esse detalhe permanece requisito de desenho, não capacidade entregue.

Exact-out, saldo, rotas, condições de LP e contas auxiliares podem invalidar replay. Onde os dados/instruções necessários não existirem, registrar incerteza e limitar o escopo, sem declarar estado exato.

## Capacidade e decisão
Avaliar resultado por tamanho e orçamento de latência, com custos e saída degradada. Se a conclusão muda drasticamente entre cenários plausíveis, não esconder a incerteza atrás de um PnL único. A ausência de controle sobre contrafactual pode justificar reduzir tamanho, melhorar dados ou manter o resultado inconclusivo.

## Shadow e live
Reexecutar offline o shadow requer reproduzir eventos, ordem/tempo de recebimento, configuração, estado inicial e temporizadores usados online. Blocos finais não descrevem sozinhos o que era conhecido em tempo real.

Na revisão da Rodada 4, a decomposição live/sim foi aceita como diagnóstico, não identidade causal automaticamente identificada. Latência, preço, taxas e saída interagem; escolher atribuição sem dupla contagem. O residual começa como **não explicado**. A/B exige considerar interferência entre trades/token, separar efeito mecânico da ordem de reação estratégica e amostra suficiente.

## Auditoria local PumpSwap (W02–W08, 2026-12-14)
A [auditoria offline de execução e perdas](../raw/processed/2026-12-14-execution-loss-audit.md) sobre 1.547.440 swaps de W02–W08 mostrou que a aproximação simples de produto constante não é uniforme entre formatos de compra: em `buy` 504/507/500 B, `quote_amount` coincide com o limite `bounded_quote_amount` (em 504 B, `user_quote_amount` aproxima a curva; em 507/492/500 B há erro mediano de 6,6%–13,3%). Além disso, há resíduos positivos de taxa além de `lp_fee + protocol_fee` em 28,8% dos `sell` 441 B, 33,9% dos `buy` 489 B e 97,6% dos `buy` 492 B (mediana de 95 bps).

Na sensibilidade do portfólio A0 (`h=300s`), substituir o estresse de −100% nas saídas `last_known` pelo último estado observado reduz a perda modelada, mas todos os cenários permanecem negativos — inclusive no diagnóstico otimista `priced_only` (com viés de sobrevivência). Isso indica lacunas no simulador e, simultaneamente, ausência de lucro demonstrado na configuração atual.

## Fonte
- [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md), modos e exemplos; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), cenários e validação.
- [Revisões do assistente](../plans/2026-12-07-revisoes-rodadas-2-a-4.md), R4-04 a R4-06. A cautela de atomicidade no descarte é análise documental do assistente, ainda sem adaptador implementado.
- [Auditoria offline de execução e perdas](../raw/processed/2026-12-14-execution-loss-audit.md) e [v3 JSON](../raw/processed/2026-12-14-execution-loss-audit-v3.json).

## Páginas relacionadas
- [Execução e Liquidez](execucao-liquidez.md)
- [Ingestão de Dados Solana](ingestao-dados-solana.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Protocolo Estatístico de Validação](protocolo-estatistico.md)
- [Contabilidade de Posições e Resíduos](contabilidade-posicoes.md)
