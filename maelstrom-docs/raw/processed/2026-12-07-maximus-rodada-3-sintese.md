# Maximus — Correções da Rodada 2 e Rodada 3 (síntese)

## Proveniência e limites
Registro por síntese elaborado pelo assistente em 2026-12-07 a partir da mensagem do fundador iniciada por “Parte 0 — Correções obrigatórias da Rodada 2”, seguida das respostas 12–16. **Não é transcrição literal nem exportação do original**; a íntegra permanece no chat. Propostas e regras abaixo são de Maximus, não decisões do fundador. Notas que mencionam o assistente identificam a revisão posterior, registrada também [separadamente](../../plans/2026-12-07-revisoes-rodadas-2-a-4.md).

## Parte 0 — Correções declaradas
1. **Rótulos:** retira coassinatura/SetAuthority como prova de mesmo controle; reclassifica como heurísticos. Ground truth exige verificação independente, ainda com exemplos públicos que precisam de escopo e cautela para negativos. Quatro classes: comprovado, heurístico forte, fraco e sintético.
2. **Retenção:** reconhece que saldo atual dividido por compras incluía estoque antigo. Propõe identidade `I_atual = I0 + B_swap − S_swap + T_in − T_out`; `deltaQ_mkt = B_swap − S_swap − T_out > 0`; `R_ret = (B_swap − S_swap − T_out)/B_swap`. Não contar recebimentos externos como acumulação. Demonstra rejeição de venda de estoque antigo e de saída mascarada por entrada externa.
3. **Sinal/ordem:** não há cancelamento determinístico da transação propagada. Se uma compra invalidada em voo confirmar, tratar posição real e acionar saída. Reservar caixa, distinguir broadcast/timeout e reconciliar. **Nesta rodada, usa ausência de delta na ATA para apoiar ausência de assinatura; o assistente contesta e a Rodada 4 corrige parcialmente.**
4. **Filtros:** rejeitados lucrativos não bastam para refutar; comparar portfólios com mesmo caixa, fila, limites e política.
5. **Contrafactual:** Modo A precifica nossa entrada/saída sobre trajetória histórica e presume reabsorção do impacto entre elas, apenas para pequeno q/profundidade; Modo B propaga estado paralelo reaplicando inputs históricos e possível arbitragem contra referência. Ainda chama a divergência de faixa de sensibilidade; revisão pede não tratá-la como limite real.
6. **A0:** AFLC reduzido a janela `W_acum`, mínimo de lotes e `F_min`, com zero vendas/transferências de saída na janela. Sequência proposta: A0; normalização por profundidade; retenção flexível e queda de LP; incompatibilidade; grafo. O total de variantes não se resume ao número de parâmetros.

## 12. Política candidata completa
Camadas necessárias propostas: universo/corte PIT, contabilidade e reserva corretas, validações técnicas, limites de exposição, ordem única por mint e saída/falhas. Filtros experimentais: histórico de retorno/hold, A0, normalização, retenção/confluência/grafo, faixa de drift e sizing por score, famílias de saída.

Fluxo inicial:
1. Token/pool elegíveis; sem posição, reserva, ordem incerta ou cooldown para o mint; caixa e slot de posição livres.
2. Carteira elegível completa A0, zero vendas/saídas e simulação de entrada aceitável.
3. `q = min(q_base, alpha_cap × capital_disponível, beta_liq × D_exec)`; rejeitar q abaixo de mínimo econômico. Sem Kelly antes de estimativa estável.
4. Reservar e enviar com `min_tokens_out`; falha por slippage só admite retry dentro do teto, TTL, gate e ausência de venda do alvo. Incerteza trava caixa até reconciliação.
5. **P1 candidata:** sair por redução de posição do alvo acima de `theta_exit`, ou `T_max`; emergências por invalidação em voo e queda de profundidade frente à entrada.
6. Reentrada só após cooldown e novo evento composto por transações posteriores ao encerramento anterior.

Estados propostos: `FLAT → SIGNAL_ACTIVE → ORDER_RESERVED → TX_BROADCAST → CONFIRMATION_UNCERTAIN → OPEN → EXIT_PENDING → EXIT_PARTIAL/EXIT_RETRYING/EXIT_UNCERTAIN → CLOSED/WRITTEN_OFF_UNEXITABLE → COOLDOWN → FLAT`. Os estados alternativos não são todos passos obrigatórios; a fonte os apresenta em uma sequência resumida, não tabela completa de transições.

Contabilizar por fluxo: SOL de entrada, taxas/tips/falhas, tokens efetivos, saídas parciais, custos de saída, resíduo e SOL/USD em cada fluxo.

## 13. Chegada tardia
Propõe indicador aproximado:

`E_prem = P_exec_in/P_alvo − 1 + c_exit_est + (F_in + F_out)/q`.

Relaciona-o ao retorno futuro do alvo condicionado ao estado. Não presume monotonicidade de drift; negativo pode significar fracasso da tese, positivo pode acompanhar continuidade. Calibração: registrar sinais sem gate, avaliar 4–5 quantis, no máximo um corte superior e eventual inferior, comparar portfólio com/sem gate e exigir platô.

**Revisão posterior:** soma não é identidade exata do retorno; q em SOL não é quantidade de tokens vendida; indicador não prevê movimento restante. A Rodada 4 separa contabilidade, características e estimativa estatística.

## 14. Comparação de saídas
Famílias: alvo, cluster, trailing sobre valor executável, parcial e tempo. Variantes: P1 alvo+tempo; P2 cluster+tempo; P3 trailing+tempo; P4 P1+parcial; P5 primeiro entre alvo/cluster e trailing+tempo. Mesmo universo de sinais, restrições financeiras e camada emergencial; execuções efetivas podem depender da disponibilidade de caixa.

Propõe pequena lista pré-registrada, grade grossa na calibração, comparação em validação com correção de multiplicidade, concentração/leave-top-3/5, drawdown e capital preso; política escolhida vai uma vez ao holdout. Nenhum valor ou família está aprovado.

## 15. Falhas de saída
| Falha | Política proposta |
|---|---|
| Cotação stale | Recalcular antes de enviar; se em voo, reconciliar antes de outra intenção de venda |
| Incluída e falhou | Debitar taxa real; escada limitada de retries com recálculo, possível aumento de slippage/prioridade e emergência |
| Liquidez insuficiente | Verificar rota secundária suportada, calcular fatia, atualizar saldo e reavaliar dentro de limites |
| Pool drenada/fechada/congelada | Verificar rota viável, parar retries inúteis e write-off do restante |

Simulação deve incluir taxas efetivas das falhas incluídas, degradação entre tentativas, custos de cada fatia, resíduo sem saída, capital travado e FX. Nesta rodada, write-off ainda aparece como encerramento de posição sem segregação completa de saldo físico; isso é corrigido na Parte 0 da Rodada 4.

## 16. Exemplos ilustrativos e conferência
Hipóteses comuns: produto constante, taxa 0,25% no input removida da curva; entrada de 2 SOL; inclusão base+prioridade 0,002 SOL padrão/0,004 urgente; tip condicional ao sucesso de 0,005/0,010 SOL. Rent de ATA considerado neutro se recuperado; a hipótese não descreve todos os mecanismos reais nem todas as posições residuais.

### A — Vencedora
Início 200 SOL/2.000.000 X (`k=400.000.000`), alvo a 0,0001 SOL/X. Primeira tentativa cotada para 19.752,96 X com min 19.357,90; terceiros elevam reserva a 205 SOL, o output cai a 18.805,69 e a tentativa falha, custando 0,002 SOL. Retry recebe 18.805,69 X; inclusão 0,007 SOL, desembolso total 2,009 SOL.

Após fluxo externo e venda do alvo, saída assumida em 280 SOL/1.428.571,43 X; swap recebe aproximadamente 3,6290 SOL, inclusão 0,007; líquido 3,6220. SOL/USD: entrada 150, saída 147.

### B — Perdedora, versão original da Rodada 3
Início 100 SOL/1.000.000 Y (`k=100.000.000`), compra recebe 19.559,78 Y; desembolso 2,007 SOL. Dump+retirada de LP levam a 40 SOL/800.000 Y (`k=32.000.000`), depois 32 SOL/1.000.000 Y. Primeira saída falha, taxa 0,002 SOL. Fatia arbitrária de 70% recebe 0,4312 SOL, custa 0,014; 30% remanescentes são baixados após retirada posterior de LP. Líquido de saída 0,4152 SOL. SOL/USD 150→148,50.

| Conferência do assistente com Decimal | A | B original (70%) |
|---|---|---|
| PnL SOL | +1,6130463635 | −1,5918447767 |
| Retorno SOL | +80,2910086% | −79,3146376% |
| PnL USD | +231,0908154 | −239,3994493 |
| Retorno USD | +76,6851885% | −79,5214912% |

São contas de cenários inventados, não evidência de rentabilidade. O assistente verificou que a mesma curva comportava 100% no estado da tentativa parcial: 0,6123997917 SOL brutos, com impacto puro de aproximadamente −1,91375%. O fatiamento não estava justificado por uma regra; a Parte 0 da Rodada 4 reconhece e compara a venda integral.

## Decisões ainda pedidas ao fundador
Família P1 inicial; universo/programas; capital/grade q/Kmax; MESE e moeda; limites de retries e write-off. A proposta de continuar para Rodada 4 não aprova nenhum desses itens.
