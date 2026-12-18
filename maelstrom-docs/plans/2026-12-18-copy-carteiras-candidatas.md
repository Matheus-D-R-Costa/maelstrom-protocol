# Triagem kill-fast — carteiras copiáveis

**Status:** draft de triagem exploratória solicitado pelo fundador em 2026-12-18; projeto formalmente encerrado sob D-007, restabelecida por D-009. **Sem capital, ordens, bot, shadow operacional, contratos, provedor pago ou nova campanha contínua.** D-006 continua encerrando a campanha anterior; D-004/D-005 permanecem seladas. Este documento fixa uma proposta de triagem, não demonstra lucro.

**Execução registrada:** o Gate 1 foi executado em 2026-12-18 com 11 chamadas públicas gratuitas, sem 429, e terminou **INCONCLUSIVO**: a primeira candidata só tinha ~11 dias recuperáveis, o universo tem apenas três endereços escolhidos após destaque e não havia inventário/transferências/liquidez para verificar o perfil copiável. Gate 2 **não foi executado**; ver [relatório do Gate 1](../raw/processed/2026-12-18-gate1-report.md). O status do projeto permanece formalmente encerrado em D-007/D-009.

**Regra geral:** apenas três etapas, em ordem. `PARAR` encerra este caminho de pesquisa nas condições e orçamento definidos; não prova que toda forma de copy trading seja impossível. `INCONCLUSIVO` também interrompe o avanço: falta dado confiável, não se presume sucesso nem fracasso. Nenhum gate autoriza gasto, transação ou reabertura automaticamente. Não otimizar limiares depois de observar o resultado.

## Perfil-alvo: rica não significa copiável

Uma carteira elegível para investigação deve gerar oportunidades que um seguidor com RPC gratuito/barato e **atraso de segundos** consiga observar e executar em ativos pós-migração, com liquidez verificável e risco limitado. O PnL do alvo é filtro de descoberta, nunca PnL do seguidor ou garantia de rentabilidade.

**Candidatas para triagem inicial:**

1. `2MpbvBtL8duQcuK653pq1piUj2KEoTzokpYdpDE7Fuzv`
2. `Bwdh18LjinKvmaaygPVukBpjisPy1VkrnzKUAYuzHuNc`
3. `35oQzQoNaDpsjvCnaWzFSPXXddb22pQM4UUAqBaUqgCo`

São três exemplos apresentados pelo fundador após destaque de performance: **não são um conjunto point-in-time representativo**. A captura GMGN mostra `7D Realized PnL +167,89%`, win rate 100% e duração média de 58 min para a primeira carteira, sem reconciliação independente. As duas compras locais de ~200 SOL são indício para investigar impacto, não prova isolada de que a carteira inteira é incopiável. Primeira venda parcial aos 29/58 segundos não demonstra que a posição inteira durou menos de 15/30 min. [Registro local e limitações](../raw/processed/2026-12-18-carteiras-candidatas-copy.md).

### Exclusões duras por candidata

Aplicar antes de reconstruir histórico longo. Todos os limiares numéricos abaixo são **critérios operacionais conservadores deste draft**, não valores empiricamente ótimos ou identificadores de fraude. `Comprovado` exige transação e estado verificáveis; dados ausentes/anômalos são `INCONCLUSIVO`, não segurança presumida.

1. **Baleia/incopiável:** descartar a candidata ao identificar uma compra comprovada com impacto próprio no preço marginal **≥5%**, calculado sobre reservas pré/pós ou fórmula validada; compras de 200 SOL são alerta para calcular impacto, não rejeição apenas pelo valor nominal. Para passar também exigir, nas compras qualificáveis da amostra: mediana de impacto **≤1%** e p90 **≤2%**. Se não houver reservas/execução confiáveis, inconclusivo.
2. **Sniper de primeiro bloco:** descartar ao comprovar compra no mesmo slot da criação do token ou da migração relevante, conforme o evento verificável; não chamar de primeiro bloco por timestamps aproximados.
3. **Spray bot multi-pool:** descartar ao observar compras em **≥3 pools diferentes em qualquer janela móvel de 5 min**, no histórico qualificado. É critério de incompatibilidade com esta triagem, não acusação de farming.
4. **Hold curto:** descartar se a mediana de duração de posições encerradas completas for **<30 min**, ou se **mais de 20%** durarem **<15 min**. Para passar exigir **≥10 ciclos completos** com inventário e saída reconciliáveis; preferência por holds de horas/dias. Uma venda parcial não é, sozinha, encerramento da posição. Sem saldo inicial, transferências ou histórico suficiente: inconclusivo.
5. **Token/pool:** operar somente pós-migração comprovada, com reserva e profundidade executável conhecidas no instante de entrada. Filtro preliminar: **≥50 SOL de reserva quote WSOL** e `q ≤1%` da profundidade executável em todas as entradas testadas. Reserva é triagem, não garantia de liquidez, preço ou capacidade de saída; ausência de evidência é inconclusiva.

Interromper imediatamente a análise daquela candidata assim que qualquer exclusão dura estiver comprovada; não reconstruir seus 30 dias. Uma falha em um único episódio só decide a candidata quando a regra acima expressamente disser que basta um episódio. Nunca classificar carteira ou token como rug apenas por desempenho, concentração, conexão de funding ou hold curto.

---

## Gate 1 — triagem gratuita e copiabilidade

**Objetivo:** testar as três candidatas e a viabilidade de dados antes de qualquer código pesado.

**Orçamento duro:** até **60 consultas HTTP gratuitas** no total, serializadas a **≤1 requisição/s**, com limite de **5 consultas por candidata na triagem inicial**; máximo **60 min de trabalho ativo**. Guardar método, horário UTC, endpoint, parâmetros, status, limites e contagem; não registrar chaves. Ao primeiro HTTP 429, bloqueio, cobrança, exigência de plano pago ou orçamento esgotado, interromper aquela rota; sem retries automáticos, sem scraping de evasão. Permite documentação/recursos locais e chamadas públicas gratuitas; não implica autorização para iniciar stream contínuo. Ao atingir uma exclusão comprovada, parar consultas dessa candidata.

**Fonte gratuita confiável:** exigir pelo menos **14 dias cronológicos contínuos recuperáveis** para um desenho mínimo 7 dias de seleção + 7 dias futuros; preferir 28–30 dias para 14+14. Para cada carteira usada no teste, paginação verificável, timestamps/slots, Buy/Sell, valor executado, custos, posições/transferências e estado de liquidez necessários aos filtros; conferir **≥30 assinaturas amostradas no total, distribuídas por ≥3 carteiras (≥10 por carteira)**, com **≥95%** recuperadas e identificadas corretamente contra transações primárias finalizadas e **100% das três candidatas** com motivo documentado. Se 30 amostras não couberem no orçamento ou a fonte não tiver histórico/transferências/estado necessários, não presumir cobertura. Registrar disponibilidade, OPEX = R$0 de caixa para a rota e tempo/rate-limit observados; custo de engenharia segue custo econômico.

**Universo inicial:** além das três vencedoras, fixar antes de observar resultados futuros uma população obtida por regras observáveis no período passado, incluindo candidatas com e sem PnL positivo. Precisa haver **≥10 carteiras distintas** com os critérios de perfil verificáveis e **≥3 elegíveis** após exclusões; também registrar recusadas e desconhecidas. Não completar a lista escolhendo vencedoras do período de teste.

| Resultado | Critério objetivo |
|---|---|
| **PASSAR** | Fonte gratuita recupera ≥14 dias e atende às verificações acima; ≥10 carteiras no universo inicial, ≥3 passam os filtros; orçamento e taxa não excedidos. |
| **PARAR** | As rotas gratuitas verificadas dentro do orçamento demonstram que nenhuma oferece ≥14 dias ou campos essenciais, ou há cobertura suficiente e **0 carteiras** elegíveis no universo; carteira incopiável é descartada individualmente no primeiro fato duro. Registrar “esta rota/perfil, neste orçamento”; não contratar nem construir indexador. |
| **INCONCLUSIVO** | Fonte não pôde ser avaliada, dados amostrais insuficientes, bloqueio/429 sem alternativa gratuita verificada, ≥1 e <3 elegíveis, ou liquidez/hold/impacto não verificáveis. Parar aqui; não converter desconhecido em rug ou em carteira segura. |

**Custo/OPEX:** o Gate 1 reporta chamadas, tempo e preço conhecido da rota. Se a única rota demonstrada for paga, `PARAR`: o OPEX máximo aceito nesta fase é **R$0/mês de desembolso**; R$500 é banca de referência/política D-005, não capital disponível.

---

## Gate 2 — teste futuro com atraso, custos e carteira limitada

**Somente após PASSAR Gate 1.** Congelar a lista e os filtros usando apenas o passado. Se houver ≥28 dias, usar **dias 1–14 para seleção** e **dias 15–28 para teste**; com apenas ≥14 e <28 dias, usar **dias 1–7 e 8–14**, rotulando a avaliação como mais fraca. Datas UTC, universo, dados indisponíveis, parâmetros e hashes devem ser escritos antes de olhar o período de teste. As três candidatas isoladas continuam estudos de caso, não substituem universo e controles.

**Três cenários principais obrigatórios:** latência de **+3 s/+3 s**, **+5 s/+5 s** e **+10 s/+10 s** na entrada/saída, desde a observação do alvo até o primeiro estado posterior verificável. O cenário de referência é **+5 s em cada ponta**, com +3/+10 s como sensibilidade obrigatória. `slot+1` só pode ser diagnóstico otimista adicional, nunca base ou critério de passagem. Se o histórico não permite observar estados/cotações após cada atraso, o caso é `INCONCLUSIVO`; não inventar preenchimento.

Comparar (i) venda espelhada proporcional quando inventário do alvo puder ser reconciliado; (ii) saída por tempo fixo congelado **60 min** como controle; e (iii) controles de mercado e carteiras aleatórias/ativas, com mesmos períodos, tamanhos, caixa e regras. Sinais sem saída, transações falhas, rejeições e possíveis perdas integrais devem permanecer no portfólio. Falta de inventário impede afirmar venda proporcional; não descartar falhas para inflar retorno. O comparativo é prospectivo no intervalo futuro; a melhor saída não é escolhida a posteriori como teste principal.

**Custo mínimo em todos os cenários:** taxa DEX do evento/pool e lado corretos + creator fee observável; quando creator fee for desconhecida ou como estresse, acrescentar **95 bps por round trip** de resíduo, sem somar de novo taxa já incluída. Somar `meta.fee` base/priority por transação sem duplicar priority; somar tips e falhas quando presentes; impacto no tamanho simulado em cada ponta, spread/slippage e custos de saída/retries. Taxas desconhecidas não são zero. Se o custo não puder ser medido, relatar faixa conservadora e não dar `PASSAR` econômico.

**Fidelidade mínima antes de confiar no Gate 2:** usar pelo menos **6 transações primárias** disponíveis na amostra, incluindo ≥3 buys e ≥3 sells e ambas as orientações se presentes; comparar custos/quantidades estimados com valores executados e pre/post balances, com divergência relativa máxima de **1%** por lado. Se uma orientação não aparecer, reportá-la como não validada e excluí-la do teste principal, sem dizer que foi validada. Divergência material ou dados insuficientes fazem o Gate 2 inconclusivo. O Gate 3 exige validação mais ampla e exata, em unidades inteiras.

**Banca, risco e OPEX:** simular D-005 com banca **R$500**, posição **R$50** e no máximo **3 posições/30%**, 70% em reserva, perda diária R$50 e gatilho acumulado R$100. Como três perdas totais podem chegar a R$150 antes do gatilho, reportar perda potencial simultânea separadamente e não chamar kill-switch de teto garantido. Repetir a comparação dos braços sob mesmas restrições; cenários que violarem `q ≤1%` da profundidade são bloqueados, não preenchidos idealmente.

Para responder à banca mínima, recalcular impacto e custo para a grade **R$500, R$1.000, R$2.500 e R$5.000**, posição até 10% e Kmax/risco equivalentes; não escalar PnL linearmente, nem mudar q para maximizar lucro após ver o resultado. A menor banca da grade com lucro após OPEX e demais gates é **mínimo observado na grade**, não mínimo universal; se nenhuma passar, informar `>R$5.000 não demonstrado` e não extrapolar.

Para cada banca e cenário de atraso, calcular `OPEX_máximo_30d = lucro operacional líquido pré-OPEX observado × (30 / dias efetivos do teste)` apenas como **normalização aritmética**, com incerteza/risco de regime e nunca como previsão mensal. Se lucro pré-OPEX ≤0, não existe OPEX positivo suportado no teste. Mostrar OPEX hipotético **R$0, R$20 e R$100/mês** e caixa da estratégia; com R$500, R$100/mês é **20% da banca/mês apenas para empatar**, antes de retorno desejado. OPEX >R$0 não é aprovado nesta fase.

**Orçamento:** usar somente dados gratuitos já demonstrados no Gate 1; máximo **4 h de análise ativa** e **300 consultas adicionais**, serializadas a ≤1/s; ao primeiro 429, parar essa rota e registrar cobertura. Não construir indexador multi-DEX ou reconciliador completo de 30 dias: se o teste demandar infraestrutura ou dados além deste limite, `INCONCLUSIVO` e parar. Evidência de que só um serviço pago permitiria o teste significa `PARAR` para esta rota gratuita.

| Resultado | Critério objetivo |
|---|---|
| **PASSAR** | Gate 1 passou; ≥3 carteiras elegíveis e ≥30 ciclos copiáveis **futuros no total**, distribuídos por ≥5 dias UTC, com ≥90% dos sinais avaliáveis/reconciliados; portfólio líquido absoluto **>R$0 após custos e OPEX R$0** em cada atraso +3/+5/+10 s; vantagem líquida **>R$0** sobre cada controle no cenário +5 s; creator fee/resíduo e perdas integrais incluídos; banca mínima da grade e OPEX máximo reportados. Não é autorização para operar. |
| **PARAR** | Com cobertura ≥90%, dados e custos suficientes, portfólio líquido **≤R$0** em +5 s após custo e OPEX **ou** não supera qualquer um dos controles; se só +slot+1/custo zero for positivo, classificar **incopiável para o setup**. Se só sobreviver a OPEX incompatível com R$500, q exceder a profundidade ou exigir infraestrutura paga, registrar **inviável para o capital atual** e parar. A orientação de encerramento de D-007 permanece vigente. |
| **INCONCLUSIVO** | <3 carteiras, <30 ciclos futuros, <5 dias, cobertura <90%, gaps/latência/saídas/custos não verificáveis, fonte limitada antes de completar a amostra ou discrepância matemática material não resolvida. Mesmo com estimativa positiva, não passar. Se +5 s passar mas +3 s ou +10 s falhar, classificar inconclusivo por sensibilidade; sem avançar. |

---

## Gate 3 — validação aprofundada, apenas após PASSAR Gate 2

Validar matemática exata da versão do programa e instrução com arredondamento inteiro, creator fee e pre/post balances; reproduzir **≥30 swaps reais independentes** cobrindo buys/sells e as duas orientações; reconciliar 100% das diferenças acima de **1 unidade mínima de token/quote** ou explicar formalmente o estado não disponível. Rever Token-2022 (hooks, delegates, fees e autoridades), mint/freeze, capacidade de venda, liquidez, drenagem, falhas, custódia e limites simultâneos de perda. Uma simulação não é prova de que se conseguirá vender.

| Resultado | Critério objetivo |
|---|---|
| **PASSAR** | Gate 2 passou; ≥30 swaps conferidos, sem divergências inexplicadas >1 unidade mínima; 100% das posições elegíveis têm estado de token/liquidez conhecido na entrada e saída; custo efetivo e limites de perda reconciliados. Então **propor** ao fundador eventual reabertura explícita; não operar por conta própria. |
| **PARAR** | Contradição matemática reproduzível que não pode ser corrigida com fonte gratuita no orçamento, rug/perda total ou risco de token que viole D-005 e não tenha controle validado, ou custo/capacidade destrua o retorno de Gate 2. D-007 permanece vigente. |
| **INCONCLUSIVO** | <30 transações verificáveis, divergência sem dados suficientes para explicação, estado histórico indisponível, autorizações/transferências opacas ou cobertura parcial. Sem implementação de proteção de produção, shadow operacional ou capital. |

O grafo está **fora desta fase**. Só considerar um experimento específico com grafo se Gate 2 demonstrar lucro líquido copiável fora da amostra **sem grafo**; qualquer reabertura formal de D-007 requer pedido explícito separado do fundador.

## Limites e rastreabilidade

- A triagem inicial não transforma as três candidatas em vencedoras point-in-time; reportar todos os nomes recusados, desconhecidos e o motivo.
- Evidência anterior: [diagnóstico de execução/perdas](../raw/processed/2026-12-14-execution-loss-audit.md) e [capacidade econômica](../raw/processed/2026-12-14-capacity-audit.md). OPEX e +95 bps são estresses/dados delimitados, não preços atuais universais.
- [Política D-005](2026-12-09-risk-policy.md) permanece aprovada; a reserva prospectiva de perda é apenas cenário candidato, sem substituir a decisão selada.
- A triagem não faz chamadas por si só e não registra resultado antes de observá-lo. Execução posterior deve guardar inventário, chamadas, falhas, lacunas e os cálculos de banca/OPEX, sem prometer rentabilidade.
