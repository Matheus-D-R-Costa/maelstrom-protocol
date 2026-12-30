# Aero Slipstream: sobrou dinheiro para o LP que recebe AERO? (D-054)

**Status:** **plano revisado e aprovado na íntegra pelo fundador** (2026-12-30), antes de qualquer nova consulta. **O piloto rodou e falhou em 3 dos 8 itens; a coleta não começou** (veja o fim da página). A primeira versão, por busca de eventos, foi aprovada e [parou no piloto por HTTP 429](https://github.com/Matheus-D-R-Costa/maelstrom-protocol/blob/2f21283/maelstrom-docs/plans/2026-12-30-aero-slipstream-lp-realizado.md). Esta versão mede por **fotos do estado**. Nenhuma consulta foi feita depois da parada e nenhum resultado de LP foi visto. D-050, v5b, v6 e gravador intocados.

**Não mudou:** pergunta, grupos, período, amostra mínima, corte de 1% e vereditos.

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

1. Dividir o período de **28/10 a 28/11/2026** (UTC) em 4.608 intervalos de 10 minutos.
2. **Sortear intervalos** com semente `20261230` e olhar **todas** as posições nascidas em cada um. Todas têm a mesma chance, inclusive as que já fecharam.
3. Seguir na ordem do sorteio até o alvo de **450 posições elegíveis por grupo**.
4. Seguir cada posição até ela sair do gauge ou por até **30 dias**. Quem fica até o fim é medido por 29 a 30 dias, até a última foto diária.

**Posição elegível:**
- entrou no gauge em até 1 hora do fim do intervalo em que nasceu, ou seja, escolheu AERO;
- vale US$ 100 ou mais na primeira foto dentro do gauge;
- grupo **ações**: um dos tokens está na lista oficial da Coinbase, incluindo ETFs;
- grupo **criptos**: um dos tokens fica fora da lista de moedas principais da D-053.

A Aero atual começou em 21/10. A primeira semana fica fora por causa da migração.

## Como as fotos funcionam
| Momento | Precisão |
|---|---|
| Nascimento | uma foto por minuto, durante os 10 minutos do intervalo sorteado |
| Vida | uma foto por dia |
| Saída ou mudança de tamanho | o trecho é dividido ao meio até **1 minuto**; se não couber no teto, 2, 5 ou 10 |

- **A precisão da saída é escolhida pelo piloto,** antes de qualquer resultado.
- **AERO:** o contrato guarda um acumulador por faixa de preço. A diferença entre duas fotos dá o AERO ganho, mesmo que o LP tenha sacado no meio.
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
- **Custos:** 0,30% para vender o AERO e gás **estimado**, de 1 milhão de unidades por movimento, pelo preço do gás no dia. As fotos não mostram as transações.
- **Fora da conta principal:** a troca para montar e desmontar o par. Mostro o resultado também com metade do capital trocada na entrada e na saída.
- **Unidade:** % por 30 dias sobre o capital, somando dólares e tempo de todas as posições do grupo.

## Regra de decisão, por grupo

| Veredito | Condição |
|---|---|
| **INCONCLUSIVO** | menos de 300 posições, 100 donos ou 8 pools; conferido primeiro |
| **PARAR** | contra segurar ≤ 0, **ou** intervalo inteiro abaixo de 1% por 30 dias |
| **SEGUE** | contra segurar ≥ 1% por 30 dias, com intervalo acima de zero; dólar no bolso > 0; e contra segurar ainda > 0 sem os 3 donos que mais ganharam |
| **INCONCLUSIVO** | qualquer outro caso |

- **Por que 1%:** com 20% do lucro de terceiros, US$ 20 mil por mês exigiriam US$ 10 milhões rendendo 1% ao mês. Isso já é cerca de 14% de tudo que havia nos pools voláteis da Aero na D-053. Abaixo disso, não cabe.
- **Intervalo de 97,5%,** porque são dois grupos. Reamostro por dono e por pool e uso o mais largo, já que posições no mesmo pool sofrem juntas.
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

**3. Outros:** pares com AERO à parte; mediana e % no azul; perda de preço, AERO e gás separados; duração; largura da faixa; e a fração das posições que não entrou no gauge.

Um grupo bom nos diagnósticos **não reverte um PARAR**.

## Piloto: a conta funciona?
**Dentro das mesmas 400 consultas,** das quais 27 já foram usadas. Não soma resultados. Se algo falhar, paro e aviso.

| Verificação | Segue se |
|---|---|
| Relógio | erro ≤ 2 segundos em 8 blocos |
| Contador de NFTs | separa os números que existem dos que ainda não nasceram |
| **Posições invisíveis** | **≤ 10% das nascidas não aparecem em nenhuma foto de minuto** |
| Dono dentro do gauge | lido em todas de até 20, e o contrato confirma 10 de 10 |
| AERO do acumulador bate com o que o gauge declara, em 6 horas | diferença ≤ 2% em 90% de pelo menos 10 |
| Fórmula de tokens bate com a retirada simulada pelo contrato | todas, com pelo menos 5 |
| Preço do pool para AERO e ETH bate com o DefiLlama | diferença ≤ 1% em 10 de 10 |
| Projeção | pelo menos 300 posições em um dos grupos, dentro do teto |

**A trava pedida pelo fundador.** O piloto mede duas frações pela numeração dos NFTs:
- **nasceram e morreram entre duas fotos de 10 minutos:** só relatada, porque a foto por minuto ainda consegue vê-las e medi-las;
- **não aparecem nem de minuto em minuto:** estas escapam de verdade, e é nelas que está a trava de 10%.

## Limites de coleta
- **Fontes, sem conta nem chave:** nó público `mainnet.base.org`, só com leituras de estado, e 5 consultas de preço ao DefiLlama. Só desta máquina, nada na OCI.
- **Teto:** 25 mil consultas ao todo, contando as 35 já feitas. O plano precisa caber em 95% disso.
- **Ritmo:** as primeiras consultas do piloto a 1 por segundo e o resto a uma a cada 0,6 segundo, o ritmo que rodou limpo na D-049. Se o piloto passar, a coleta segue a 0,6. São no máximo cerca de 4 horas.
- **HTTP 401, 403 ou 429: paro e aviso,** sem repetir nem trocar de servidor.
- **Falha comum da rede:** até 3 tentativas, todas contadas.
- **Falha não vira zero.** Posição sem dado completo sai da amostra e é contada. Acima de 5% de falhas, o grupo fica INCONCLUSIVO.
- **D-050 tem prioridade.** Nada roda de 30 minutos antes a 30 minutos depois de cada bloco.

## O que este teste não responde
- São dois meses de um protocolo novo. O AERO pago pode mudar a qualquer momento.
- Mede LPs reais, não o melhor robô possível.
- Uma pessoa pode ter várias carteiras.
- Acordos por fora, como bônus de projetos a LPs, não aparecem.
- Contra segurar supõe proteção perfeita contra a variação do preço. Na prática, ela custa e talvez não exista para vários tokens.
- **Posições que vivem menos de 1 minuto podem escapar.** A numeração diz quantas são, não quanto capital tinham.
- **Quem sai e volta com a mesma liquidez entre duas fotos** conta como se não tivesse saído.
- **Mudança de tamanho abaixo de 1%** é datada na foto do dia, sem refinar.

## Execução, depois da aprovação
1. O registro do 429 é arquivado, e o piloto roda.
2. Se passar, coleta completa direto. Durante ela, acompanho só contagens.
3. Conferência independente, relatório, commit e push.

## Script
Código em `tools/lp/aero_lp.py` (fotos) e `tools/lp/aero_math.py` (conta e regra, sem mudança), com 17 testes simulados. Um deles roda o piloto inteiro, e outro a coleta e o relatório, contra uma rede falsa.

- **Preço em dólar:** o do próprio pool, ancorado em stablecoin, WETH, cbBTC ou AERO, nessa ordem. Esses três usam o pool com mais USDC no começo do período. Par sem nenhuma âncora fica fora e é contado. Stablecoins valem US$ 1.
- **Tamanho da amostra:** o piloto escolhe entre 450, 400, 350 e 300 por grupo, o maior que couber.
- **Se um grupo for raro demais,** o teste segue com o outro, e o raro fica INCONCLUSIVO.
- **Fim de semana:** só trechos com a mesma liquidez nas duas pontas, comparados com trechos de segunda a sexta das mesmas ações.

## Histórico (2026-12-30)
- **Primeiro piloto:** parou porque o script supunha blocos de 2 segundos. A Base passou a 0,2 segundo em 05/11. O relógio agora é lido da rede, com erro de até 0,8 segundo.
- **Segundo piloto:** a primeira busca de eventos (`eth_getLogs`) recebeu HTTP 429, num trecho de 100 blocos. As 34 consultas anteriores passaram.
- **Decisão do fundador:** trocar eventos por fotos do estado, com teto de 25 mil consultas.

## Resultado do piloto por fotos (2026-12-30)
**Não passou. A coleta completa não começou** e nenhum resultado de LP foi calculado. Foram 307 consultas novas, sem nenhum bloqueio; o total é 342. As últimas 150 rodaram a uma a cada 0,62 segundo. Dados em [`pilot.json`](../raw/processed/2026-12-30-aero-slipstream-lp/pilot.json).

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
- **AERO, causa provável:** a conta usa o acumulador gravado, que só anda quando alguém mexe no pool. O gauge soma também o AERO ainda não gravado. As três falhas são de dois pools, USDC/EDEL e WETH/msETH. A correção não foi testada.
- **Preço:** a causa não foi determinada. Pode ser o pool, o DefiLlama ou diferença de horário.

**Falha do desenho, que nenhuma trava pegava:** nascem tantas posições que a projeção enche a amostra com **6 intervalos de 10 minutos**. Seriam 450 posições por grupo, mas só 6 momentos do período. Os dois do piloto caíram em sábados, 07/11 e 28/11, com a bolsa fechada. O intervalo por dono e por pool não corrige isso. Mesmo se o piloto tivesse passado, a amostra seria fraca.
