# Maelstrom: existe um motor de US$ 20 mil/mês sem capital de partida nem distribuição própria?

**Parecer independente · 30/12/2026 · Discussão solicitada pelo fundador.** Base: [decisões](../../DECISIONS.md), [índice](../../index.md), relatórios e páginas locais citados, atualização do fundador. Nenhuma consulta externa ou execução de teste. Os critérios abaixo são propostas de descarte, não decisões do projeto. Não confundir uma conta de viabilidade com receita observada.

## Resposta direta

**1. Não conheço uma oportunidade que eu consiga defender como aprovada em todas as restrições.** Não é uma prova de inexistência em 2026/27. É uma decisão de alocação de tempo: eu não começaria a construir outro motor hoje. Encontrei uma hipótese de protocolo que merece, no máximo, um dia para tentar derrubá-la: **um vault que financia diretamente uma parcela de dívida já existente, repartindo com o devedor a diferença entre o que ele paga e o que o credor recebe**. O precedente é o pareamento P2P dos antigos Morpho Optimizers. Não reivindico invenção do mecanismo. A pergunta nova para o Maelstrom é se há margem acessível em um mercado grande sem trazer os dois lados do zero.

**2. Se pudesse mudar uma única restrição, eu permitiria distribuição técnica pseudônima, limitada à fase de lançamento.** Continuaria sem exposição pessoal, sem construir uma audiência de varejo, sem prospecção comercial recorrente e sem depender de um operador humano para cada decisão. Aceitaria fazer o trabalho inicial de colocar um módulo auditável dentro do caminho de usuários que já movimentam dinheiro. Isso relaxa a exigência de aquisição inteiramente passiva. Se você já aceita esse trabalho inicial, não é preciso mudar outra restrição: o próximo teste é verificar se existe esse canal de fato.

**3. Pump.fun merece uma distinção, não uma promessa.** A curva antes da migração é um mercado diferente de PumpSwap. Eu não descartaria que algumas carteiras tenham informação persistente. Descartaria tratar o lucro delas como receita disponível ao seu vault sem medir quanto sobra para a próxima ordem e qual tamanho ela suporta. A tese de pequeno capital próprio e a de um vault de milhões podem dar respostas opostas no mesmo conjunto de trades.

## 1. A pergunta que os 52 registros mudaram

Não são 52 experimentos independentes: há decisões de escopo, emendas, testes com dados compartilhados e encerramentos. Seria errado estimar a probabilidade do próximo acerto pela fração de iniciativas que passaram. O que se repete é mais útil: em cada mercado, uma parte diferente da receita aparente deixa de pertencer ao entrante.

| Evidência do projeto | Inferência que eu usaria daqui para frente |
|---|---|
| [PumpSwap W02–W08](2026-12-14-capacity-audit.md): 0/60 cenários positivos | Uma seleção relativamente melhor pode continuar perdendo. A curva de execução muda com o tamanho. |
| [Gate v5b](2026-12-21-hyperliquid-gate-v5b-report.md), D-012/013/040 | Resultado da carteira, retorno do seguidor e erro de reconstrução são três objetos diferentes. A leitura final de v5b/v6 continua pendente. |
| D-014 a D-024, D-052 | Encontrar carteiras, estimar um fator e combiná-los em um produto são dificuldades distintas. Na [reversão curta](2026-12-30-hyperliquid-reversao-report.md), nem zerar custos salvou a tese. |
| D-025/026/035 e D-036/039 | A sonda de especialistas e o piloto de remuneração de liquidez falharam por razões diferentes. O tamanho do fundo alterou a relação entre prêmio e risco. |
| D-028/034/035 | Proteger ou informar terceiros pode ser útil, mas não é o negócio de geração de retorno escolhido. |
| D-029 a D-033, D-037/038 | Janela, competição, dados e capacidade importam antes de um backtest elaborado. Uma transação atômica não financia o intervalo entre duas transações. |
| [Meteora D-041–048](2026-12-30-meteora-taxa-recente-report.md) | O resultado de LPs existentes não identifica a rentabilidade do próximo SOL depositado. |
| [Aero D-049](2026-12-30-aero-gestor-etapa2-report.md) e [BOLD D-051](2026-12-30-liquity-porta-tamanho-report.md) | O concorrente é a alternativa gratuita. Na Liquity, o teste foi formalmente inconclusivo por falta de dados; US$ 260 mil/mês é uma estimativa favorável, não receita comprovada. |

Aceito a crítica à Yearn: esperar 60 segundos desde a abertura não mede quanto tempo sobrou **depois de a execução ficar lucrativa**. Retiro essa sugestão. O exemplo de US$ 1 bi × 10% ao ano dá US$ 8,33 mi/mês, 24 vezes abaixo de US$ 200 mi, mesmo se todo esse rendimento fosse vendido em leilão. É uma ilustração, não uma medição do fluxo da Yearn. A [D-053](../../plans/2026-12-30-primos-meteora-porta-tamanho.md) já registra o plano sobre outras DEXs concentradas; não as conto como descoberta nova. HIP-3 Growth Mode continua sendo D-050. Transições de hedge ficam para depois de 21/01, nos limites do [gravador D-040](../../plans/2026-12-28-v6-gravador.md) e de D-012.

## 2. O trilema econômico, sem misticismo

Um protocolo pode conseguir capital sem patrimônio próprio. Um operador pode conseguir fluxo sem audiência. Um sistema pode funcionar sem trabalho diário. O difícil é combinar as três coisas **quando a fonte do lucro é pública e copiável**:

- Se o pagamento é aberto, atômico e dispensável de capital, o concorrente replica a transação. Alguma combinação de leilão, prioridade e competição tende a capturar o excedente.
- Se o lucro remunera risco entre duas datas, alguém precisa imobilizar balanço. Um empréstimo flash não resolve. O vault transfere essa exigência aos depositantes, que comparam risco, saída e remuneração com o que já usam.
- Se o contrato cria um mercado próprio, você pode cobrar por coordenação. Agora precisa de adoção. Código imutável limita poderes, mas não fornece a primeira contraparte, nem torna imutáveis os ativos e protocolos externos.

Isso não é um teorema de impossibilidade. É uma pergunta de diligência: **qual recurso escasso você controla antes de ter dinheiro, marca ou fluxo?** Seu recurso inicial é conseguir projetar, verificar e integrar contratos de forma que terceiros possam avaliar o risco sem confiar na sua identidade. Isso reduz o custo de confiança; não substitui o canal de distribuição.

### US$ 50 milhões é uma régua muito baixa para algumas receitas

Interpreto a meta como US$ 240 mil anuais recorrentes **para o fundador** após custos operacionais, antes de impostos pessoais. Não confundo receita com valorização de token, TVL ou lucro de terceiros. Para tornar as contas favoráveis, começo com OPEX zero. Com US$ 5 mil/mês de despesas, multiplique os requisitos lineares por 1,25. Em performance fee, recuperação de perdas e meses ruins tornam a renda mais irregular do que a média.

| Modelo | Com US$ 50 mi no mercado, capturando 10% | O que precisa acontecer para US$ 20 mil/mês |
|---|---:|---|
| 20% de performance sobre excedente | US$ 5 mi geridos | 24% ao ano de lucro elegível simples sobre esses US$ 5 mi |
| 0,50% ao ano sobre saldo | US$ 5 mi geridos | Só US$ 2.083/mês; precisa de US$ 48 mi **geridos** |
| 5 bps por operação | US$ 5 mi de volume mensal capturado | Só US$ 2.500/mês; precisa de US$ 40 mi/mês **capturados** |
| 10% da economia gerada a usuários | US$ 5 mi efetivamente atendidos | Economia de 48% ao ano sobre esse saldo |

As duas primeiras linhas usam estoque médio; a terceira usa fluxo por mês. O mesmo dólar pode girar repetidamente, mas não pode estar livre em duas posições simultâneas. E 10% de participação já é uma suposição agressiva para um desconhecido. O meu filtro seria trabalhar de trás para frente: `receita necessária → base monetizável → participação exigida → canal que entrega essa participação`.

## 3. Uma hipótese que ainda merece um dia: capturar a diferença entre juros pagos e recebidos

### O mecanismo e o precedente

Em um pool de crédito, a taxa que um devedor paga é maior que o rendimento recebido por um depositante. Uma parte financia a reserva do protocolo; outra decorre de haver dinheiro disponível para saque, mas sem tomador. **Não é um spread inteiramente gratuito: alguém está sendo pago pela liquidez disponível.**

Exemplo didático: US$ 100 depositados, US$ 80 emprestados a 8% a.a., 10% dos juros retidos pelo protocolo. O credor recebe `80 × 8% × 90% / 100 = 5,76% a.a.`. A diferença entre 8% e 5,76% é 2,24 pontos. Não existem US$ 2,24 em caixa esperando um bot: para capturar parte disso, alguém precisa abrir mão da disponibilidade imediata e assumir risco de crédito, liquidação ou refinanciamento.

**Desenho candidato:** um vault de prazo definido para um único par de colateral e dívida. Tomadores aderem voluntariamente à migração de dívida, com custo máximo assinado; depositantes aceitam um prazo de resgate. Em épocas, o contrato casa principal e duração compatíveis. Um executor pode usar flashloan apenas para migrar a dívida e o colateral atomicamente, se a rota permitir. O principal fica financiado pelo vault depois da transação. Se não houver pareamento, o caixa fica na alternativa passiva definida e o tomador mantém sua posição original. Não presumir que o protocolo de origem deixe substituir a dívida de terceiros sem consentimento.

No exemplo de 2,24 pontos: 1 ponto de economia para o devedor, 0,75 ponto de prêmio ao credor e 0,49 ponto para cobrir tudo mais. Se risco, caixa ocioso, gás e liquidação custarem 0,30 ponto, sobram **19 bps anuais** ao operador. Isso requer **US$ 126,3 milhões médios efetivamente casados**. Um erro de crédito de 1% sobre a carteira inteira apaga mais de cinco anos dessa margem se o operador absorver a perda. Se o depositante a absorver, a comparação com a aplicação gratuita precisa incorporar esse risco.

O precedente histórico são os [Morpho Optimizers](https://github.com/morpho-org/morpho-optimizers). Não suponho que estejam ativos nem que o Morpho Blue entregue essa arquitetura automaticamente. A referência para medir o diferencial seria [Aave V3](https://github.com/aave/aave-v3-core), com contrato e versão vigentes a identificar numa pesquisa futura. D-034/035 discutiu refinanciamento como produto de proteção. Aqui a receita vem de financiar **o prazo inteiro** com o dinheiro dos depositantes, não de cobrar pela troca da dívida. É uma diferença real, embora não torne o mercado virgem.

### Onde provavelmente morre

1. **Dois lados precisam aderir.** Publicar um ERC-4626 não traz devedores. Se precisar pagar incentivos ou negociar integrações recorrentes, falha nas restrições originais.
2. **O spread cresce quando o capital fica ocioso.** Com baixa utilização, há poucos tomadores. Com alta utilização, o juro pode subir, mas a saída de emergência fica mais difícil. Multiplicar o maior spread pelo maior saldo em datas distintas superestima a oportunidade.
3. **A conta muda ao deslocar capital.** Retirar depósitos e dívida altera utilização, curva e remuneração da alternativa passiva. Concorrentes podem oferecer diretamente crédito mais barato. Um contrato próprio ainda precisa resolver oráculos, inadimplência, liquidação e vencimento sem depender de intervenção humana. Não há garantia de refinanciamento no prazo.
4. **A margem pode ser uma remuneração justa pelo risco.** É preciso superar a melhor alternativa acessível de prazo, colateral e risco semelhantes, inclusive mercados diretos. Caso contrário, a D-049 se repete.

### Porta gratuita de um dia — somente tamanho, antes de escrever Solidity

**Pergunta:** existe receita suficiente mesmo dando ao operador condições generosas? Não afirmo que o mercado específico tenha hoje US$ 50 milhões elegíveis. Isso é a primeira medição, não uma premissa. O piloto usaria apenas dados públicos disponíveis sem cobrança, em uma futura autorização.

1. Fixar Ethereum, Aave V3, dívida variável em USDC e colateral WETH, 180 dias UTC completos anteriores ao teste, sem substituir o par depois de olhar o resultado. Fontes candidatas: endereços e ABIs versionados do [Aave Address Book](https://github.com/bgd-labs/aave-address-book), eventos `ReserveDataUpdated`, `Supply`, `Withdraw`, `Borrow`, `Repay` e `LiquidationCall` do Pool, índices e saldos dos tokens de depósito/dívida. Usar consultas públicas gratuitas ou exportações existentes; sem exigir conta paga ou nó próprio. Contar empréstimos em aberto, não soma bruta de originações.
2. Primeiro, usar **toda** a dívida variável USDC como limite otimista para o par. Por intervalo entre mudanças de taxa, integrar `dívida × max(taxa variável − taxa de fornecimento, 0) × duração/ano`. Mesmo ativo, mesma convenção anual, sem misturar APY e APR. Agregar em seis blocos de 30 dias. Se o universo amplo já falha, não reconstruir contas. Se passar, restringir à dívida suportada por WETH elegível, sem atribuir integralmente a cada colateral a mesma dívida.
3. Fixar como cenário de descarte 10% de participação na dívida, 20% de captura da diferença pelo operador e zero custo. Isso dá **2% do diferencial agregado**. São hipóteses otimistas de participação, não máximos físicos. Para receber US$ 20 mil/mês, o diferencial do mercado precisa ser de **US$ 1 milhão/mês**. Com spread de 2,24 pontos, são ~US$ 536 milhões de dívida média, antes das demais perdas. A 1% de participação, o requisito sobe para ~US$ 5,36 bilhões.
4. **PARAR** se a dívida elegível média for inferior a US$ 50 milhões, se o diferencial médio não alcançar US$ 1 milhão por 30 dias, ou se, excluído o melhor bloco, a média dos cinco restantes ficar abaixo disso. Também parar como produto se só existir acesso por adesão manual recorrente, custódia discricionária ou cadastro incompatível. Se não houver cobertura reconciliável de 95% do tempo, ou faltarem dados históricos gratuitos para restringir o colateral no dia, **INCONCLUSIVO e parar o trabalho**. Não converter ausência de registros em zero.
5. Sobreviver significa apenas que há espaço contábil. A próxima pergunta seria quanto da dívida permaneceria casada por prazo, depois de custos e de concorrência. Nenhum dado histórico público demonstra quantos devedores aceitariam um novo contrato.

**Por que essa é minha única candidata nova:** o pagador já existe, os juros são verificáveis e não é uma disputa pelo primeiro bloco. **Por que eu não a aprovo:** não há ainda canal de adesão, prova de vantagem sobre os precedentes nem evidência do volume elegível. A porta de um dia serve para dizer não barato. Se não houver uma via plausível de distribuição dos dois lados, eu nem gastaria o dia.

## 4. E o copy trading na Pump.fun?

### O que foi e não foi testado

Pump.fun antes da graduação usa uma curva de negociação. PumpSwap é um AMM que negocia, entre outros, tokens migrados. O [programa escolhido na Fase 0](../../wiki/estrategia-acumulacao.md) e os testes W02–W08 não são uma avaliação integral da curva pré-migração. A [nota sobre o estudo 14%/3%](../../wiki/evidencia-estudo-copy-trading.md) também deixa claro que o modelo publicado pressupõe reprodução imediata e uma sequência de ordens do alvo que não reage ao seguidor. Portanto, **não temos um PARAR empírico universal para Pump.fun**, mas também não herdamos os 3% da literatura.

Há uma seleção particularmente perigosa aqui: procurar os primeiros compradores de tokens que chegaram à PumpSwap elimina de saída os lançamentos que não graduaram. O destino futuro vira filtro de entrada. E, para quem copia, a compra original já deslocou o preço; a venda original também pode consumir a liquidez antes de o seguidor sair.

### A ideia que eu preservaria: medir a persistência quando ninguém está seguindo

Separaria dois tipos de carteira que podem exibir o mesmo PnL. A primeira descobre demanda que continuaria existindo sem ela. A segunda costuma comprar antes de uma fila de seguidores que financia sua venda. Um ranking comum premia ambas. **Para o usuário do vault, a pergunta é se a vantagem sobrevive quando ele é o último da fila.** Isso aprofunda a hipótese de [anti-farming](../../wiki/selecao-carteiras-anti-farming.md); não é uma frente totalmente inédita.

O diagnóstico seria definir, **só no período de formação**, quais endereços aparecem repetidamente logo depois de cada alvo em tokens distintos. No período seguinte, separar entradas pelo nível de perseguição já observável no instante da decisão. Comparar com entradas em mints de idade, reservas e fluxo prévio semelhantes. Se o ganho do alvo existir apenas quando os seguidores recorrentes chegam antes de nós, ele provavelmente não é vendável como índice. Isso não demonstra intenção, coordenação nem causalidade; notícias e lançamentos podem produzir coincidências.

**Quem paga?** Em uma operação direcional lucrativa, a valorização precisa se transformar em SOL realizável contra a curva ou compradores posteriores. A valorização do estoque não cria automaticamente comprador para a saída de um fundo. Se o mecanismo depender da compra dos próprios usuários para remunerar a carteira observada, descartar. Não há prêmio contratual.

### O teto que eu verificaria antes de procurar os melhores traders

Com performance de 20%, o vault precisa de US$ 100 mil de lucro elegível mensal. Para cada **mint independente** use a soma das nossas entradas, sem contar o mesmo fluxo várias vezes quando cinco alvos compram juntos. As seguintes quantidades são cenários, não a liquidez medida da Pump.fun:

| Entrada total por mint | Retorno líquido médio por dólar | Ganho médio por mint | Mints independentes necessários por mês |
|---:|---:|---:|---:|
| US$ 100 | 5% | US$ 5 | 20.000 |
| US$ 500 | 5% | US$ 25 | 4.000 |
| US$ 1.000 | 2% | US$ 20 | 5.000 |
| US$ 2.500 | 2% | US$ 50 | 2.000 |

Na segunda linha são ~133 mints/dia e US$ 2 milhões de entradas/mês. Com duração média hipotética de 2 h, 25% de utilização e chegadas uniformes, o capital médio necessário seria ~US$ 22,2 mil (`2 mi × 2 / (720 × 0,25)`). Isso exigiria produzir US$ 100 mil de lucro sobre US$ 22,2 mil médios no mês. A baixa necessidade de capital é consequência de assumir **90 giros mensais da banca com 5% de ganho médio líquido sobre o negociado**. É exatamente o que falta provar. Picos de simultaneidade, liquidez de saída e concentração podem inviabilizar a conta.

Há uma diferença útil: se o motor comportasse somente US$ 500 mil de entradas/mês a 5% líquidos, geraria US$ 25 mil de lucro próprio antes de despesas, mas só US$ 5 mil de performance para o gestor. **Uma estratégia de baixa capacidade, se existir, pode valer mais como operação própria do que como vault.** Não há demonstração de nenhum desses retornos.

### Porta gratuita de um dia: eu só aceitaria uma prova de cobertura e capacidade

Antes de reabrir qualquer campanha, verificar a existência de dados públicos históricos acessíveis com custo zero. Referências de especificação para eventual uso: [Pump — documentação pública](https://github.com/pump-fun/pump-public-docs), instruções e contas da versão histórica, transações Solana com posição no bloco, `meta.err`, `meta.fee`, instruções internas, saldos pré/pós, `Create`, compras, vendas, conclusão da curva e migração. O [inventário da P0](../../wiki/viabilidade-coleta-p0.md) não garante essa cobertura. Uma cotação atual ou um ranking de graduadas não substitui os dados.

1. **Fixar antes dos retornos:** 30 dias completos de formação e 30 de avaliação, todos os lançamentos do recorte, inclusive os mortos. Se a fonte não permitir um universo completo, exigir desenho amostral com probabilidade de inclusão conhecida; não multiplicar uma amostra de vencedores pelo tamanho da rede. Em um dia, verificar a fonte e auditar 100 mints sorteados por criação, em blocos de horários estratificados. Não prometer reconstruir dois meses do zero.
2. **PARAR esta rota gratuita** se não houver índice histórico gratuito pesquisável, se menos de 95 dos 100 tiverem sequência e custos reconciliáveis, ou se só houver dados de graduadas. Relatar como inconclusivo sobre alpha. Não tentar compensar falhas escolhendo novos mints. A [P0 anterior](../../wiki/viabilidade-coleta-p0.md) já mostrou inversões intrasslot e limites de RPC em outra amostra; eu esperaria que dados fossem o primeiro obstáculo.
3. Se houver base pronta, medir o volume real de compras externas na curva, excluindo transferências, taxas e repetições da mesma execução. Fixar, para este cenário, participação agregada ≤1% das compras externas e margem líquida hipotética de 5%. Para US$ 100 mil/mês, exigir **US$ 200 milhões/mês de fluxo elegível**. Se nem o universo amplo atingir isso, parar esse modelo. Se amostrado, só rejeitar por tamanho se o limite superior razoável da estimativa ficar abaixo do corte. Com fluxo desconhecido, não declarar aprovação. Esses limites são hipóteses de negócio e não prova de que 1% seja executável ou 5% seja o máximo.
4. **Só numa avaliação posterior:** seleção sem conhecimento futuro, simular a próxima compra e a saída proporcional após vendas do alvo, ambas com atraso mínimo fixado (ex.: 30 s e estresse de 120 s), impacto próprio, taxas, falhas e passagem para o AMM. Reportar a cauda direita e perdas de tokens mortos; comparar com mints pareados e com a ausência de seguidores recorrentes. Uma posição sem saída não pode desaparecer do denominador. Um teste de um dia não provaria recorrência.

**Minha decisão:** não abriria coleta da Pump.fun agora. Se já houver uma base gratuita pronta, vale verificar a cobertura. Sem ela, não construiria um indexador para descobrir se vale construir um indexador. A campanha PumpSwap de D-006 continua encerrada.

## 5. Qual única restrição relaxar?

### Distribuição inicial, sob pseudônimo

O meu objetivo seria **conseguir que um contrato já utilizado possa chamar o seu módulo por vantagem econômica verificável**. Não recomendo virar influencer nem vender relatórios; a D-028 já resolveu essa divergência. O produto continuaria sendo um mecanismo financeiro automatizado. A concessão é aceitar trabalho de integração e reputação técnica **no lançamento**, em vez de exigir que o mercado encontre o contrato sozinho.

Por que esta e não outra?

- **Adiar os US$ 20 mil** já está implícito em exigir um caminho, não dinheiro no primeiro dia. Aceitar US$ 500 iniciais é útil como evidência de demanda, mas não cria capacidade nem distribuição.
- **Aceitar KYC** poderia ampliar o acesso a alguns canais. Sozinho, não cria retorno nem traz capital. Se a atividade exigir identificação por lei ou pelo protocolo, respeitar a exigência ou abandonar a rota. Operar fora do Brasil não garante dispensa.
- **Aportar US$ 100 mil** ainda exigiria 20% líquidos ao mês sem retirar o principal. Isso não resolve a meta por conta própria.
- **Aceitar trabalho recorrente** abriria a via de auditoria e consultoria, possivelmente melhor para caixa imediato, mas mudaria o tipo de negócio que você quer construir.

### O produto que eu tentaria distribuir

Minha preferência seria um **módulo de economia verificável para vaults de crédito existentes**, começando por provar se existe uma diferença de juros que possa ser repartida. O consumidor da integração seria um contrato com capital ou fluxo existente. A proposta para ele: “esta regra só recebe a parcela contratada de uma economia mensurável, sob as mesmas condições de risco”. Não cobraria por uma economia fictícia projetada até o vencimento: usar dívida efetivamente viva, juros efetivamente pagos, custos e referência independente observável. Um benchmark que o próprio módulo consegue deslocar precisa ser invalidado ou limitado. A regra de retorno do credor é separada da de economia do tomador; o mesmo dólar não remunera os dois integralmente.

Não é preciso começar criando um novo mercado de crédito. Primeiro provar em papel que o módulo teria alguma vantagem sobre o melhor caminho existente. Se a única melhoria depender da criação de um mercado bilateral próprio, o problema comercial dobra. Eu exigiria evidência de interesse dos dois lados antes de considerar o custo de um contrato.

**Conta de escala para uma taxa equivalente líquida de 20 bps/ano sobre saldo médio efetivamente atendido**, sem confundir TVL do integrador com saldo convertido:

| Saldo médio atendido | Receita mensal antes de despesas fixas |
|---:|---:|
| US$ 3 milhões | US$ 500 |
| US$ 15 milhões | US$ 2.500 |
| US$ 60 milhões | US$ 10.000 |
| US$ 120 milhões | US$ 20.000 |

Essas são metas de adoção, não uma previsão. Integrar um vault de US$ 120 milhões que só aloca 5% ao módulo rende US$ 1.000/mês nesse cenário. Vinte integrações desse tamanho podem exigir exatamente o trabalho comercial que você rejeita. Por isso, privilegiaria uma interface comum replicável e descartaria adaptações sob medida.

### O teste de distribuição que eu faria antes do contrato

Em um dia futuro, depois de sobreviver à porta de tamanho, selecionar **uma família de contratos** com convenção pública de integração. Conferir código, permissões, histórico de alocações e propostas públicas, incluindo integrações que saíram. Perguntar: um módulo externo sem operador privilegiado consegue realmente receber capital? Quem escolhe, quem remove, quem assume perdas? Uma listagem de interface não prova alocação.

**Regra proposta:** procurar no mínimo três integrações independentes de módulos externos comparáveis com alocações reais não subsidiadas por seus criadores e mantidas por 90 dias. Se só houver integrações internas, contratos comerciais obrigatórios, identidade incompatível ou necessidade de suporte manual por cliente, parar esse canal. Se o saldo elegível somado de todo o canal nem atingir US$ 120 milhões, parar o modelo de 20 bps mesmo com 100% de participação. A 10% de penetração seriam necessários US$ 1,2 bilhão elegíveis. Dados insuficientes são inconclusivos. A evidência mais forte posterior seria uma integração independente em simulação, com limite sugerido por quem alocaria, antes de qualquer depósito.

Uma publicação técnica pseudônima, um simulador reproduzível e uma integração de referência são um esforço inicial finito. Nenhum deles é promessa de distribuição automática. Se for necessária curadoria semanal, negociação de limites a cada cliente ou resgate manual para evitar perda, o produto reprova mesmo que o backtest seja bom. E sem capital próprio grande ainda existem custos de implantação, auditoria independente e operação; não há orçamento comprovado para isso.

## 6. O que eu faria com meu próximo dia de trabalho

**Primeiro, o papel do capital.** Quem precisa dele, em qual contrato, por quanto tempo e quanto já paga para obtê-lo? Se eu não conseguir apontar uma receita recorrente suficiente e um caminho até o pagador, não escreveria Solidity. Se só puder gastar uma hora, olharia primeiro a possibilidade de integração externa no crédito; um “não” ali economiza o estudo inteiro.

**Segundo, preservar a opção de copy sem confundir crença com evidência.** Eu manteria a análise de transições de hedge para a janela já combinada, sem mudar a v6, e trataria Pump.fun como questão separada de capacidade. Não chamaria sinal agregado não testado de refutado, nem usaria essa distinção para contornar a regra de parada.

**Por fim, o critério que me faria mudar de opinião:** mostrar um pagador recorrente, a base elegível depois dos custos e uma integração independente que distribua o mecanismo sem precisar da sua imagem ou do seu trabalho diário. Eu daria mais peso a esses três fatos do que a mais um gráfico de rentabilidade retrospectiva. Com as evidências de hoje, a meta continua uma ambição de negócio, não uma propriedade demonstrada de nenhum motor.
