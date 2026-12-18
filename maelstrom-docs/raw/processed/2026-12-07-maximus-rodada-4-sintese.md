# Maximus — Correções da Rodada 3 e Rodada 4 (síntese)

## Proveniência e limites
Registro por síntese elaborado pelo assistente em 2026-12-07 a partir da mensagem do fundador iniciada por “Parte 0 — Correções obrigatórias da Rodada 3”, seguida das respostas 17–21. **Não é transcrição literal ou arquivo exportado do Maximus.** A íntegra está na conversa. Recomendações são atribuídas a Maximus; não são decisões do fundador. As ressalvas posteriores estão no [registro de revisões](../../plans/2026-12-07-revisoes-rodadas-2-a-4.md).

## Parte 0 — Sete correções declaradas
### 1. Reconciliação e idempotência
Unidade primária vira `signature` vinculada a `intent_id`, com `meta.err`, `meta.fee`, pre/postBalances e pre/postTokenBalances e contexto de confirmação. Sucesso atualiza posição pelos deltas daquela transação; falha incluída debita taxa. Expiração exige blockHeight finalized maior que lastValidBlockHeight e busca por assinatura; ATA é só auditoria auxiliar.

Rebroadcast dos mesmos bytes assinados mantém assinatura e não cria nova execução na cadeia canônica. Alterar blockhash/min-out/prioridade cria nova assinatura e não substitui automaticamente a anterior. Nova transação só após estado terminal ou mecanismo on-chain explícito que garanta exclusividade. Menciona durable nonce/intent guard como opções a especificar, não soluções prontas.

**Ressalva da revisão:** ausência em consulta RPC ainda exige cobertura histórica/contexto; `confirmed` operacional e finalização contábil precisam de reconciliação. Não presumir ausência só por resposta nula.

### 2. Write-off e resíduos
Separa valor contábil zero, tokens físicos em `residual_holdings`, fechamento operacional `CLOSED_WRITTEN_OFF`, quarentena do mint e eventual `post_writeoff_recovery`. Propõe liberar Kmax de posições ativas e monitorar resíduo passivamente. Reentrada requer segregação de lote/position_id ou isolamento/liquidação do resíduo; não reescrever resultado antigo se houver recuperação.

### 3. Venda integral no exemplo B
Reconhece que o teto de 70% era arbitrário. No mesmo estado: vender tudo rende aproximadamente 0,6124 SOL brutos/0,5964 líquidos após custos de saída, PnL −1,4106 SOL/−70,28%, em vez de −79,31%. Impacto puro 1,91% e com taxa aproximadamente 2,16%; distingue impacto de slippage e fatiamento.

Passa a recomendar venda integral emergencial quando viável e marginalmente positiva, fatiando apenas em inviabilidade ou em outras condições. **O assistente contesta generalizar o melhor resultado daquele cenário para qualquer emergência; continua política candidata.**

### 4. Retenção conservadora
Reconhece proxy, reconcilia `I_atual = I0+B−S+Tin−Tout` com saldos, trata divergências/dados incompletos como bloqueio do sinal. Ao mudar cluster, recalcula usando membros e eventos conhecidos naquele instante e marca `cluster_composition_changed`; não reescreve decisões históricas com vínculos futuros.

### 5. Contrafactual
S1 impacto localizado; S2 replay de inputs com propagação; S3 propagação descartando swaps cujo min-out/max-in decodificável seria violado. Reconhece que exact-out/saldos, arbitragens e operações de LP também podem ficar inviáveis. Cenários são heurísticos, não limites matemáticos do resultado live.

### 6. Contabilidade, características e previsão
Retorno realizado SOL: `(soma saídas brutas − custos saída)/(soma entrada swap + custos entrada) − 1`; moeda de referência usa câmbio de cada fluxo. Isso exige escopo de caixa/lote completo, não é retorno temporal universal de portfólio.

Separa drift de mercado, impacto/taxa de entrada, custo de liquidação imediata e inclusão/q de uma estimativa estatística incerta do retorno futuro. Cita multiplicador de breakeven como algébrico, sem especificação completa na resposta.

### 7. Controles e variantes
O1–O8: universo PIT, corte/ALTs, validação Mint/pool, contabilidade, ordem/reconciliação, reservas/limites/slippage/kill-switch, emergência, registro de variantes. X1–X6: seleção; A0; retenção/LP; gate de preço; incompatibilidade; grafo e saída. Toda variante entra em `M_total`, mesmo descartada. **A revisão posterior ressalva que registrar tentativas não resolve sozinho seleção adaptativa e que parâmetros de emergência ainda exigem definição.**

## 17. Dataset mínimo e testes
Cinco blocos delimitados às pools/programas e candidatas:
1. Ciclo de vida de pools, mints/pares, taxas/mutações; transações incluídas bem-sucedidas e falhas, assinatura/ordem/metadados/instruções/inner/balances/CUs; bloco/altura/tempo, prioridades/tips quando disponíveis e referência SOL/USD.
2. Estado inicial e alterações de pools; vault balances para produto constante, snapshots de tick arrays/bins mais eventos para CLMM/DLMM; estado histórico Mint/autoridades em cada corte.
3. Histórico sem t_recv usa ordenação e atraso parametrizado. Live grava recebimento/decisão/envio/evento/inclusão com tempo e posição intrasslot.
4. Resolver ALTs pela execução histórica (`meta.loadedAddresses` ou snapshot histórico), não pelo estado atual.
5. Histórico sob demanda de candidatas e labels de infraestrutura versionados por data.

Testes propostos: reproduzir swaps reais com arredondamento inteiro do programa; canário de prefixo (mesmas decisões até corte em dados truncados/completos); auditar ALTs, lacunas e inventário.

**Ressalvas posteriores:** vault balances não bastam universalmente para todo estado de programa; histórico on-chain não registra preflight rejeitado ou envio nunca incluído; replay live precisa preservar ordem/tempo de chegada e conhecimento, não só blocos finais. Relógio monotônico não é UTC sincronizado entre máquinas.

## 18. Avaliação temporal e multiplicidade
Burn-in >= maior janela histórica/grafo; calibração; validação de variantes pré-registradas; holdout futuro selado, idealmente seguido de forward shadow. Se revisar após holdout, usar período futuro novo. Propõe embargo >= Tmax+cooldown e purga para posições não cruzarem fronteiras.

Decompor tokens novos/recorrentes e carteiras antigas/recém-descobertas. Registrar `M_total`, grades grossas, platôs e correção Holm-Bonferroni/benchmark bootstrap entre variantes. **Revisão:** número de tentativas não é correção automática de testes adaptativos; dependências, família de testes e consultas repetidas precisam de método definido. Regras de informação/labels nos splits não são garantidas só pelo tamanho do embargo.

## 19. Quantidade de evidência
Argumenta que dependência, assimetria e concentração tornam contagem bruta de trades inadequada. Propõe contagens de blocos, `1/soma(si²)` para diversidade de tokens/clusters por risco/capital, inflação de variância por autocorrelação e bootstrap de horizontes.

**Inconsistência preservada:** descreve poder para detectar efeito igual ao MESE acima de zero, mas critério de aprovação pede IC acima do MESE. A revisão pede separar essas hipóteses. Herfindahl é diversidade/concentração, não número automático de observações independentes.

Uma semana: informativa para falhas de engenharia e parcialmente para execução, geralmente insuficiente para persistência econômica/regimes. Não garante conter caudas ausentes nem permite fabricar evidência por reamostragem.

## 20. Robustez
Sem reotimizar candidato congelado: aumentar custos/falhas, atrasar entrada e saída/ordenação, leave-top-k trades/tokens/clusters, segmentar regimes, comparar S1/S2/S3 com saídas conservadoras e perturbar parâmetros. Fatores 1,5×/2×/3×, atrasos 1–3 slots e ±15%–25% são ilustrações, não valores escolhidos.

Resultados devem mapear pontos de quebra e concentração. Dependência de grandes vencedores é diagnóstico; não prova por si só ausência de vantagem. Cenários não cobrem toda reação estratégica.

## 21. Shadow, piloto e live-to-sim
Quatro condições propostas: integridade técnica e testes de falha; fidelidade replay/live; evidência econômica com risco/capacidade; controles mínimos de capital, posição, kill-switch e reconciliação **antes** do piloto.

Shadow paralelo e possível A/B live versus não executado. Decomposição proposta: latência/inclusão + curva/preço + taxas/falhas + saída/resíduo + residual endógeno. **Revisão:** efeitos interagem e podem ser contados duas vezes; residual deve começar como não explicado. Randomização precisa lidar com interferência entre trades/token e distinguir efeito mecânico de reação manipulativa.

Interrupções: limites de perda/drawdown; falha de reconciliação/dados; custo/latência; reação adversarial; IC abaixo do piso ou orçamento esgotado. **Revisão:** monitorar repetidamente IC convencional exige controle sequencial ou avaliações planejadas; pausa de risco não equivale a refutação estatística.

## Decisões ainda reservadas ao fundador
Universo/programas/dados e orçamento; moeda/MESE/OPEX; iterações/holdouts e evidência mínima; capital/risco do piloto; A/B. Nenhuma delas está aprovada nesta resposta. O próximo bloco do questionário é a Rodada 5 (perguntas 22–26).
