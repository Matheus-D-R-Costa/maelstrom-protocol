# Aero Slipstream: sobrou dinheiro para o LP que recebe AERO? (D-054)

**Status:** **ENCERRADA como INCONCLUSIVA** (2026-12-30). O piloto final falhou em 2 dos 8 itens, e a regra combinada não permite quarta versão. A coleta não começou e **nenhum resultado de LP foi calculado** (veja o fim da página). O fundador aprovou esta última revisão antes das consultas, depois do [piloto anterior, que também falhou](https://github.com/Matheus-D-R-Costa/maelstrom-protocol/blob/e7bbeb3/maelstrom-docs/plans/2026-12-30-aero-slipstream-lp-realizado.md). D-050, v5b, v6 e gravador intocados.

**Regra de parada, decidida pelo fundador:** se este piloto também falhar, a D-054 fecha como **INCONCLUSIVA**, sem quarta versão.

**Não mudou:** pergunta, grupos, período, corte de 1% e os limites do piloto de 10%, 2% e 1%. **Os vereditos ganharam só exigências,** nenhuma folga.

| O que falhou | O que muda |
|---|---|
| 29,9% de posições invisíveis | foto a cada **2 segundos**, no lugar de 1 minuto |
| AERO certo em 7 de 10 | soma o AERO que o gauge reconhece e o pool ainda não gravou |
| Preço fora em 2 de 10 | os dois preços passam a ser lidos **no mesmo horário** |
| Amostra em só 6 momentos | **60 a 240 momentos** de 20 segundos, espalhados pelo mês |

**Pergunta:** quem pôs liquidez em pares voláteis da Aero na Base e recebeu AERO terminou com mais dólares do que se tivesse só segurado os mesmos tokens?

**Dois grupos, julgados em separado:** ações tokenizadas da Coinbase e criptos.

**Fora daqui:** simular estratégia, montar Vault, usar capital ou mexer em contratos.

## O que já se sabe, só por documentação e código
- **O subsídio é pequeno por desenho.** A Aero mira pagar em AERO [cerca de 1,2 vez as taxas do pool](https://app.aero.xyz/docs/features/gauges), numa faixa saudável de 1,1 a 1,4. Quem recebe AERO cede as taxas. O ganho extra previsto fica entre 9% e 29% do que o LP recebe. O [relatório da D-053](../raw/processed/2026-12-30-primos-meteora-report.md) mediu de 21% a 31%.
- **As ações parecem abertas a qualquer endereço.** A [documentação da Base](https://docs.base.org/specifications/b20/tokenized-stocks-on-base.md) diz que ter e negociar no mercado secundário não pede permissão. O KYC fica na emissão e no resgate.
- **Mas o emissor pode bloquear.** O padrão B20 aceita listas de bloqueio, pausa e até [confisco de saldo](https://docs.base.org/build-on-base/issue-rwa/seize-and-cancel-units.md). Um Vault bloqueado prenderia o dinheiro de todos.
- **Há restrição legal.** As ações são vendidas só fora dos Estados Unidos, em jurisdições elegíveis. A Etapa 0 mede o acesso no contrato, não a permissão jurídica.
- **O preço de referência para no fim de semana,** e o pool continua aberto.
- **Sair em menos de 5 blocos,** cerca de 1 segundo, perde todo o AERO. É o padrão no código do gauge.

**Expectativa:** cética. Na Meteora, o lucro ficou entre 12% e 30% das taxas. Os critérios abaixo não mudam por isso.

## Etapa 0: acesso sem KYC (concluída, passou)
**As 38 ações com pool que paga AERO aceitam qualquer endereço.** Testei as regras de transferência, endereços nunca usados e uma transferência simulada de cada uma, em 8 consultas ([`stage0.json`](../raw/processed/2026-12-30-aero-slipstream-lp/stage0.json)).

- **As 38 usam a mesma lista de bloqueio.** Quem entrar nela trava em todas. O confisco usa outra lista.
- **Ação nova na amostra** só entra se tiver exatamente as mesmas regras de transferência e não estiver pausada.

## Como sortear sem viés
Partir de carteiras ou pools de hoje favoreceria quem sobreviveu. Na Aero, cada posição é um NFT numerado em ordem de criação, e o contador pode ser lido em qualquer data.

1. Dividir o período de **28/10 a 28/11/2026** (UTC) em 138.240 momentos de 20 segundos.
2. **Sortear momentos** com semente `20261230`, respeitando a parte de cada tipo de horário no período.
3. Olhar **todas** as posições nascidas em cada momento sorteado, sem parar no meio por ter juntado o bastante. Todas têm praticamente a mesma chance, inclusive as que já fecharam.
4. Seguir cada posição até ela sair do gauge ou por até **30 dias**. Quem fica até o fim é medido por 29 a 30 dias, até a última foto diária.

| Tipo de horário, em Nova York | Parte do período | Em 60 momentos | Em 180 momentos |
|---|---:|---:|---:|
| Pregão, das 9h30 às 16h | 18% | 11 | 33 |
| Noite de dia útil e feriado de 26/11 | 44% | 26 | 78 |
| Fim de semana, do fechamento de sexta à abertura de segunda | 38% | 23 | 69 |

**Não reforcei o pregão além da sua parte real.** Isso exigiria pesos na conta e aumentaria a incerteza.

**Posição elegível:**
- entrou no gauge em até 1 hora do fim do momento em que nasceu, ou seja, escolheu AERO;
- vale US$ 100 ou mais na primeira foto dentro do gauge;
- grupo **ações**: um dos tokens está na lista oficial da Coinbase, incluindo ETFs;
- grupo **criptos**: um dos tokens fica fora da lista de moedas principais da D-053.

A Aero atual começou em 21/10. A primeira semana fica fora por causa da migração.

## Como as fotos funcionam
| Momento | Precisão |
|---|---|
| Nascimento | uma foto a cada **2 segundos**, durante os 20 segundos |
| Primeira hora | 11 fotos, de 5 segundos a 1 hora depois, cada vez mais espaçadas |
| Vida | uma foto por dia |
| Saída ou mudança de tamanho | o trecho é dividido ao meio até **1 minuto**; se não couber no teto, 2, 5 ou 10 |

- **A precisão da saída é escolhida pelo piloto,** antes de qualquer resultado.
- **AERO:** o contrato guarda um acumulador por faixa de preço. A diferença entre duas fotos dá o AERO ganho, mesmo que o LP tenha sacado no meio. A parte ainda não gravada entra pela mesma fórmula do gauge, na mesma foto.
- **Sem espiar o futuro:** a posição entra na primeira foto em que aparece no gauge e sai pelo preço da primeira foto em que não está mais. É como copiar com um pequeno atraso.

## A conta
Tudo em dólares, pelo preço do próprio pool no bloco de cada foto.

| Medida | Conta |
|---|---|
| **Dólar no bolso** | valor na saída + AERO − valor na entrada − custos |
| **Contra segurar** (principal) | o mesmo, mas comparado com segurar os tokens da entrada |

- **Por que a segunda é a principal:** se VVV dobrar, quase todo LP de VVV ganha em dólar sem mérito nenhum. Contra segurar, sobra só o que o LP ganhou ou perdeu por ser LP.
- **AERO:** já sem a comissão de indicação, vendido a cada foto, ou seja, pelo menos uma vez por dia. Não carrega aposta no preço do AERO.
- **O último trecho antes da saída** não conta AERO. Na precisão escolhida, são no máximo 10 minutos.
- **Saída rápida demais:** se a última foto dentro do gauge tem menos de 5 blocos de vida, o AERO é zero, como a multa do contrato.
- **Custos:** 0,30% para vender o AERO e gás **estimado**, de 1 milhão de unidades por movimento, pelo preço do gás no dia. As fotos não mostram as transações.
- **Fora da conta principal:** a troca para montar e desmontar o par. Mostro o resultado também com metade do capital trocada na entrada e na saída.
- **Unidade:** % por 30 dias sobre o capital, somando dólares e tempo de todas as posições do grupo.

## Regra de decisão, por grupo

| Veredito | Condição |
|---|---|
| **INCONCLUSIVO** | menos de 300 posições, 100 donos, 8 pools ou **30 momentos**; ou menos de **5 momentos em pregão ou 5 em fim de semana**; ou mais de 5% de falhas. Conferido primeiro |
| **PARAR** | contra segurar ≤ 0, **ou** intervalo inteiro abaixo de 1% por 30 dias |
| **SEGUE** | contra segurar ≥ 1% por 30 dias, com intervalo acima de zero; dólar no bolso > 0; e contra segurar ainda > 0 sem os 3 donos que mais ganharam |
| **INCONCLUSIVO** | qualquer outro caso |

- **Por que 1%:** com 20% do lucro de terceiros, US$ 20 mil por mês exigiriam US$ 10 milhões rendendo 1% ao mês. Isso já é cerca de 14% de tudo que havia nos pools voláteis da Aero na D-053. Abaixo disso, não cabe.
- **Intervalo de 97,5%,** porque são dois grupos. Reamostro por dono, por pool e **por momento** e uso o mais largo, já que posições do mesmo pool ou da mesma hora sofrem juntas.
- **A conta principal favorece a tese:** deixa de fora a troca do par e a queda do rendimento quando entra mais dinheiro. Por isso, um PARAR é forte.
- **SEGUE não é PASSAR.** Só permite propor o próximo plano.
- **Se os dois grupos derem PARAR,** a Aero é encerrada.

## Diagnósticos, sem efeito no veredito
**1. Fim de semana, só nas ações.** Para posições abertas nos dois momentos, separo o resultado entre o fechamento de sexta em Nova York e segunda às 10h30, uma hora após a abertura, e o resto da semana. O AERO entra em cada período pelo que foi acumulado. Isso mostra se a reabertura come o ganho. Em 27/11, a bolsa fechou às 13h.

**2. Quem ganha.** Classifico o dono pelo que ele é, não pelo resultado:

| Tipo | Como identifico |
|---|---|
| Carteira comum | sem código, ou conta comum com delegação |
| Carteira-contrato | código conhecido, como Safe ou Coinbase Smart Wallet |
| ALM ou outro contrato | qualquer outro código |

Para cada tipo: capital, resultado e parte do lucro. Também mostro quanto do lucro fica com os 10 maiores. **Uma carteira comum pode ser um robô;** isso eu não consigo separar com certeza.

**3. Horário de nascimento:** resultado separado para pregão, noite e fim de semana, nos dois grupos.

**4. Vida curta.** A fração que some em até 1 minuto e, por grupo, a duração de cada posição, com faixas de menos de 1 hora e de 1 hora a 1 dia.

**5. Outros:** pares com AERO à parte; mediana e % no azul; perda de preço, AERO e gás separados; duração; largura da faixa; e a fração das posições que não entrou no gauge.

Um grupo bom nos diagnósticos **não reverte um PARAR**.

## Piloto: a conta funciona?
**Até 1.200 consultas novas,** nos 12 primeiros momentos do sorteio: 2 em pregão, 5 à noite e 5 no fim de semana. Na rede falsa, usou cerca de 500; a rede real tem muito mais pools. Não soma resultados.

| Verificação | Segue se |
|---|---|
| Relógio | erro ≤ 2 segundos em 8 blocos |
| Contador de NFTs | separa os números que existem dos que ainda não nasceram |
| **Posições invisíveis** | **≤ 10% das nascidas não aparecem em nenhuma foto** |
| Dono dentro do gauge | lido em todas de até 20, e o contrato confirma 10 de 10 |
| **AERO bate com o que o gauge declara** | diferença ≤ 2% em 90% de pelo menos 10, com no máximo 3 por pool |
| Fórmula de tokens bate com a retirada simulada pelo contrato | todas, com pelo menos 5 |
| **Preço do pool para AERO e ETH bate com o DefiLlama** | diferença ≤ 1% em 10 de 10, nas mesmas 5 datas |
| Projeção | pelo menos 20 posições no piloto; e 345 esperadas em um dos grupos, com 60 momentos ou mais, dentro do teto |

- **O que são as invisíveis.** Para até 3 por momento, o piloto acha o bloco exato do nascimento e separa: nasceu e morreu **no mesmo bloco**, ou viveu menos de 2 segundos, dentro ou fora do gauge.
- **As de mesmo bloco contam nos 10%,** embora não consigam ganhar AERO. Tirá-las seria afrouxar o limite. Se forem muitas, só elas podem reprovar o piloto.
- **AERO em prazo menor.** A comparação vai de 5 minutos a 1 hora, no lugar de 6 horas, porque poucas posições duram tanto. O limite de 2% é o mesmo.
- **Preço: a causa não está provada.** O piloto anterior não guardou o horário do DefiLlama. Agora leio o pool no horário que ele informar. Se a causa for outra, o item falha de novo.
- **O que não conta como falha:** queda de rede e pausa pela D-050. O script continua do ponto salvo.

## Limites de coleta
- **Fontes, sem conta nem chave:** nó público `mainnet.base.org`, só com leituras de estado, e 5 consultas de preço ao DefiLlama. Só desta máquina, nada na OCI.
- **Teto:** 25 mil consultas ao todo, contando as 342 já feitas e o piloto. O plano precisa caber em 95% disso.
- **Ritmo:** uma consulta a cada 0,6 segundo, que rodou limpo no piloto anterior. São no máximo cerca de 4h30.
- **HTTP 401, 403 ou 429: paro e aviso,** sem repetir nem trocar de servidor.
- **Falha comum da rede:** até 3 tentativas, todas contadas.
- **Falha não vira zero.** Posição sem dado completo sai da amostra e é contada.
- **D-050 tem prioridade.** O próprio script se recusa a rodar de 30 minutos antes a pelo menos 30 minutos depois de cada bloco.

## O que este teste não responde
- São dois meses de um protocolo novo. O AERO pago pode mudar a qualquer momento.
- Mede LPs reais, não o melhor robô possível.
- Uma pessoa pode ter várias carteiras.
- Acordos por fora, como bônus de projetos a LPs, não aparecem.
- Contra segurar supõe proteção perfeita contra a variação do preço. Na prática, ela custa e talvez não exista para vários tokens.
- **Posições que vivem menos de 2 segundos podem escapar.** A numeração diz quantas são, não quanto capital tinham.
- **Quem entra no gauge depois do momento sorteado** e sai entre duas fotos da primeira hora também pode escapar.
- **Quem sai e volta com a mesma liquidez entre duas fotos** conta como se não tivesse saído.
- **Mudança de tamanho abaixo de 1%** é datada na foto do dia, sem refinar.

## Execução, depois da aprovação
1. O piloto roda.
2. Se falhar, a D-054 fecha como INCONCLUSIVA e eu registro o motivo.
3. Se passar, coleta completa direto. Durante ela, acompanho só contagens.
4. Conferência independente, relatório, commit e push.

## Script
Código em `tools/lp/aero_lp.py` (fotos) e `tools/lp/aero_math.py` (conta e regra), com 19 testes simulados. Um deles roda o piloto inteiro, e outro a coleta e o relatório, contra uma rede falsa.

- **Preço em dólar:** o do próprio pool, ancorado em stablecoin, WETH, cbBTC ou AERO, nessa ordem. Esses três usam o pool com mais USDC no começo do período. Par sem nenhuma âncora fica fora e é contado. Stablecoins valem US$ 1.
- **Tamanho da amostra:** o piloto escolhe a melhor precisão de saída e, com ela, o maior número de momentos que couber entre 240, 180, 120, 90 e 60.
- **Se um grupo for raro demais,** o teste segue com o outro, e o raro fica INCONCLUSIVO.
- **Fim de semana:** só trechos com a mesma liquidez nas duas pontas, comparados com trechos de segunda a sexta das mesmas ações.

## Histórico (2026-12-30)
- **Primeiro piloto:** parou porque o script supunha blocos de 2 segundos. A Base passou a 0,2 segundo em 05/11. O relógio agora é lido da rede, com erro de até 0,8 segundo.
- **Segundo piloto:** a primeira busca de eventos (`eth_getLogs`) recebeu HTTP 429, num trecho de 100 blocos. As 34 consultas anteriores passaram.
- **Decisão do fundador:** trocar eventos por fotos do estado, com teto de 25 mil consultas.

## Resultado do piloto anterior, com uma foto por minuto (2026-12-30)
**Não passou. A coleta completa não começou** e nenhum resultado de LP foi calculado. Foram 307 consultas novas, sem nenhum bloqueio; o total é 342. As últimas 150 rodaram a uma a cada 0,62 segundo. Dados em [`pilot-fotos-por-minuto.json`](../raw/processed/2026-12-30-aero-slipstream-lp/pilot-fotos-por-minuto.json).

| Verificação | Resultado | |
|---|---|---|
| Relógio | erro máximo de 0,8 s | passou |
| Contador de NFTs | separa existentes de futuros | passou |
| **Posições invisíveis** | **425 de 1.422, ou 29,9%** (limite 10%) | **falhou** |
| Dono no gauge | 20 de 20 lidos, 10 de 10 confirmados | passou |
| **AERO** | **7 de 10 dentro de 2%** (mínimo 9) | **falhou** |
| Fórmula de tokens | 10 de 10 | passou |
| **Preço** | **8 de 10 dentro de 1%**; AERO passou do limite em 10/11 (1,001%) e 16/12 (1,134%) | **falhou** |
| Projeção | cabe no teto, com 450 por grupo e precisão de 1 minuto | passou |

**O que os dados salvos mostram, sem novas consultas:**
- **Posições invisíveis:** 41,6% num intervalo e 22,2% no outro. Entre duas fotos de 10 minutos, 60,6% nasceram e morreram.
- **O giro rápido visível está nas criptos.** Das elegíveis que entraram no gauge na primeira metade do intervalo, 65 de 99 criptos saíram em menos de 5 minutos, contra 4 de 225 ações. O grupo das invisíveis não é conhecido.
- **AERO, causa provável:** a conta usa o acumulador gravado, que só anda quando alguém mexe no pool. O gauge soma também o AERO ainda não gravado. As três falhas são de dois pools, USDC/EDEL e WETH/msETH. A correção desta revisão usa a fórmula do contrato e passou na rede falsa, mas não na real.
- **Preço:** a causa não foi determinada. Pode ser o pool, o DefiLlama ou diferença de horário.

**Falha do desenho, que nenhuma trava pegava:** nascem tantas posições que a projeção enche a amostra com **6 intervalos de 10 minutos**. Seriam 450 posições por grupo, mas só 6 momentos do período. Os dois do piloto caíram em sábados, 07/11 e 28/11, com a bolsa fechada. O intervalo por dono e por pool não corrige isso. Mesmo se o piloto tivesse passado, a amostra seria fraca.

## Encerramento: piloto final (2026-12-30)
**Veredito: INCONCLUSIVO, por falha do piloto.** Não é um PARAR: o teste não mediu se os LPs ganham ou perdem. Foram 810 consultas novas, sem bloqueio; o total é 1.152 de 25 mil. Dados em [`pilot.json`](../raw/processed/2026-12-30-aero-slipstream-lp/pilot.json).

| Verificação | Resultado | |
|---|---|---|
| Relógio | erro máximo de 0,8 s | passou |
| Contador de NFTs | separa existentes de futuros | passou |
| Posições invisíveis | 15 de 375, ou 4,0% (limite 10%) | passou |
| Dono no gauge | 20 de 20 lidos, 10 de 10 confirmados | passou |
| **AERO** | **17 de 30 dentro de 2%** (mínimo 27) | **falhou** |
| Fórmula de tokens | 10 de 10 | passou |
| **Preço** | **9 de 10 dentro de 1%**; AERO em 10/11 ficou em 1,0007% | **falhou** |
| Projeção | 180 momentos e saída com precisão de 1 minuto, em 19.100 consultas | passou |

**Por que o AERO falhou: erro meu na conferência.** Na foto final, minha conta bateu com o gauge nas 30 posições. Nas 13 que falharam, o gauge ainda declarava zero na foto inicial, segundos após a entrada, e minha conta já contava algum AERO. A causa provável é um prazo de multa maior que os 5 blocos que supus; não li essa configuração. A conta da coleta também usava os 5 blocos, então o erro não era só do teste.

**Por que o preço falhou:** ler os dois preços no mesmo horário quase não mudou nada em 10/11. A hipótese do horário não explica essa data, e a causa continua desconhecida. **Este item reprova o piloto sozinho,** mesmo sem o erro do AERO.

**O que o piloto mostrou sobre os LPs, sem valor de veredito.** São só 12 momentos, contados por posição e não por capital:

| Saíram do gauge em | Ações (75) | Criptos (84) |
|---|---:|---:|
| até 1 minuto | 1 | 47 |
| 1 a 5 minutos | 2 | 20 |
| 5 minutos a 1 hora | 66 | 12 |
| 1 hora a 1 dia | 6 | 3 |
| mais de 1 dia | **0** | **2** |

- **Quase ninguém fica parado.** Só 2 de 159 posições passaram de 1 dia. Isso combina com robôs que refazem a faixa o tempo todo, mas o piloto não seguiu os donos para confirmar.
- **As invisíveis:** 12 viveram menos de 2 segundos dentro do gauge, e 3 nasceram e morreram no mesmo bloco.
- **Lição de desenho:** cada refazer de faixa cria outro NFT. Medir por posição corta a estratégia de um mesmo dono em pedaços.
