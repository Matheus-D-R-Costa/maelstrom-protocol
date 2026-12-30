# Aero Slipstream: sobrou dinheiro para o LP que recebe AERO? (D-054)

**Status:** **aprovado integralmente pelo fundador** (2026-12-30), com a medida contra segurar os tokens e o corte de 1%. Script e testes publicados antes de qualquer consulta. **Etapa 0 passou; o piloto parou duas vezes, a segunda por HTTP 429**, e aguarda o fundador (veja o fim da página). D-050, v5b, v6 e gravador intocados.

**Pergunta:** quem pôs liquidez em pares voláteis da Aero na Base e recebeu AERO terminou com mais dólares do que se tivesse só segurado os mesmos tokens?

**Dois grupos, julgados em separado:** ações tokenizadas da Coinbase e criptos.

**Fora daqui:** simular estratégia, montar Vault, usar capital ou mexer em contratos.

## O que já se sabe, só por documentação e código
- **O subsídio é pequeno por desenho.** A Aero mira pagar em AERO [cerca de 1,2 vez as taxas do pool](https://app.aero.xyz/docs/features/gauges), numa faixa saudável de 1,1 a 1,4. Quem recebe AERO cede as taxas. O ganho extra previsto fica entre 9% e 29% do que o LP recebe. O [relatório da D-053](../raw/processed/2026-12-30-primos-meteora-report.md) mediu de 21% a 31%.
- **As ações parecem abertas a qualquer endereço.** A [documentação da Base](https://docs.base.org/specifications/b20/tokenized-stocks-on-base.md) diz que ter e negociar no mercado secundário não pede permissão. O KYC fica na emissão e no resgate.
- **Mas o emissor pode bloquear.** O padrão B20 aceita listas de bloqueio, pausa e até [confisco de saldo](https://docs.base.org/build-on-base/issue-rwa/seize-and-cancel-units.md). Um Vault bloqueado prenderia o dinheiro de todos.
- **Há restrição legal.** As ações são vendidas só fora dos Estados Unidos, em jurisdições elegíveis. A Etapa 0 mede o acesso no contrato, não a permissão jurídica.
- **O preço de referência para no fim de semana,** e o pool continua aberto.
- **Sair em menos de 5 blocos,** cerca de 10 segundos, perde todo o AERO. É o padrão no código do gauge.

**Expectativa:** cética. Na Meteora, o lucro ficou entre 12% e 30% das taxas. Os critérios abaixo não mudam por isso.

## Etapa 0: acesso sem KYC, até 40 consultas
Só leitura e simulação, sem enviar transação. Vale para cada ação com pool que paga AERO.

| Verificação | A ação fica se |
|---|---|
| Regras de quem envia, recebe e movimenta o token | sem regra ou só lista de **bloqueio**; lista de **permissão** reprova |
| Três endereços nunca usados | os três autorizados |
| Transferência simulada do pool para um endereço novo | funciona |
| Pool, gauge e gerenciador de posições da Aero | autorizados |
| Pausa | não está ativa |

- **Regra que eu não conseguir ler reprova.** Ação reprovada sai do teste.
- **Se nenhuma passar,** o teste segue só com criptos.
- **Também relatado:** quem pode bloquear, pausar ou confiscar, e se já usou esses poderes. Não reprova, mas pesa contra um Vault.

## Como sortear sem viés
Partir de carteiras ou pools de hoje favoreceria quem sobreviveu. Na Aero, cada posição é um NFT numerado em ordem de criação.

1. Achar o primeiro e o último número criados entre **28/10 e 28/11/2026** (UTC).
2. **Sortear números** nesse intervalo, com semente `20261230`. Posições fechadas ou de pools mortos têm a mesma chance.
3. Ler na ordem do sorteio até **600 posições elegíveis por grupo**.
4. Seguir cada posição até o fechamento ou por **30 dias**, o que vier antes. Assim todas têm o mesmo prazo.

**Posição elegível:**
- entrou no gauge em até 1 hora da criação, ou seja, escolheu AERO;
- depósito inicial de US$ 100 ou mais;
- grupo **ações**: um dos tokens está na lista oficial da Coinbase, incluindo ETFs;
- grupo **criptos**: um dos tokens fica fora da lista de moedas principais da D-053.

A Aero atual começou em 21/10. A primeira semana fica fora por causa da migração.

## A conta
Tudo em dólares, pelo preço do próprio pool no bloco de cada evento.

| Medida | Conta |
|---|---|
| **Dólar no bolso** | retiradas + taxas + AERO + saldo no fim − depósitos − custos |
| **Contra segurar** (principal) | o mesmo, mas comparado com segurar os tokens depositados |

- **Por que a segunda é a principal:** se VVV dobrar, quase todo LP de VVV ganha em dólar sem mérito nenhum. Contra segurar, sobra só o que o LP ganhou ou perdeu por ser LP.
- **AERO:** o valor líquido que o gauge pagou, já sem multa e comissão, no preço do momento do saque. O ainda não sacado conta no fim.
- **Custos:** gás real de cada transação e 0,30% para vender o AERO.
- **Fora da conta principal:** a troca para montar e desmontar o par. A coleta não identifica com segurança quem fez a troca só para isso. Mostro o resultado também com metade do capital trocada na entrada e na saída.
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
| ALM ou outro contrato | qualquer outro código, ou depósito feito por endereço diferente do dono |

Para cada tipo: capital, resultado e parte do lucro. Também mostro quanto do lucro fica com os 10 maiores. **Uma carteira comum pode ser um robô;** isso eu não consigo separar com certeza.

**3. Outros:** pares com AERO à parte; mediana e % no azul; perda de preço, AERO e gás separados; duração; largura da faixa; e posições que preferiram taxas.

Um grupo bom nos diagnósticos **não reverte um PARAR**.

## Piloto: a conta funciona?
**Até 400 consultas.** Não soma resultados. Se algo falhar, paro e aviso.

| Verificação | Segue se |
|---|---|
| Estado antigo da Base disponível no nó público | 6 de 6 blocos do período |
| Números sorteados têm criação registrada | ≥ 95% de 40 |
| Liquidez que entrou menos a que saiu bate com o contrato | 20 de 20 |
| AERO dos eventos bate com o AERO emitido na mesma transação | 10 de 10 |
| Preço do pool para AERO e ETH bate com o DefiLlama | diferença ≤ 1% em 10 de 10 |
| Projeção da coleta | cabe no teto e chega à amostra mínima em pelo menos um grupo |

## Limites de coleta
- **Fontes, sem conta nem chave:** nó público `mainnet.base.org`; a lista oficial de ações da Coinbase, em 1 consulta; e até 10 consultas de preço ao DefiLlama. Só desta máquina, nada na OCI.
- **Teto:** 15 mil consultas ao todo, uma por segundo, uma conexão. São cerca de 4 a 5 horas.
- **O nó é gratuito e limitado.** A Base diz que reduziu o limite de leitura em outubro. **HTTP 401, 403 ou 429: paro e aviso,** sem repetir nem trocar de servidor.
- **Falha não vira zero.** Posição sem dado completo sai da amostra e é contada. Acima de 5% de falhas, o grupo fica INCONCLUSIVO.
- **D-050 tem prioridade.** Nada roda de 30 minutos antes a 30 minutos depois de cada bloco.

## O que este teste não responde
- São dois meses de um protocolo novo. O AERO pago pode mudar a qualquer momento.
- Mede LPs reais, não o melhor robô possível.
- Uma pessoa pode ter várias carteiras.
- Acordos por fora, como bônus de projetos a LPs, não aparecem.
- Contra segurar supõe proteção perfeita contra a variação do preço. Na prática, ela custa e talvez não exista para vários tokens.

## Execução, depois da aprovação
1. Script e testes simulados publicados antes de qualquer consulta.
2. Etapa 0 e piloto, com relatório curto. **Paro ali se falhar.**
3. Se passarem, coleta completa. Durante ela, acompanho só contagens.
4. Conferência independente, relatório, commit e push.

## Detalhes do script, fixados antes dos dados
Código em `tools/lp/aero_lp.py` (coleta) e `tools/lp/aero_math.py` (conta e regra), com 15 testes simulados.

- **Preço em dólar:** o do próprio pool, ancorado em stablecoin, WETH, cbBTC ou AERO, nessa ordem. Esses três usam o pool com mais USDC no começo do período. Par sem nenhuma âncora fica fora e é contado.
- **Stablecoins valem US$ 1.**
- **Fim do prazo:** exatamente 30 dias após a criação, em blocos de 2 segundos. O piloto confere o relógio.
- **Gás:** dividido entre os NFTs que a transação tocou. Se o teto de consultas não couber todos os recibos, leio uma amostra aleatória e aplico o custo médio ao resto.
- **Tamanho da amostra:** o piloto diz quantas posições cabem no teto, até 600 por grupo. Fixo o número antes de ler resultados.
- **Falha comum da rede:** até 3 tentativas, todas contadas. Bloqueio não tem segunda tentativa.
- **Regra de ação tokenizada:** só passa lista de bloqueio. Lista de permissão, regra invertida ou união de listas reprova.
- **Fim de semana:** só trechos sem depósito nem retirada, comparados com trechos de segunda a sexta das mesmas ações.

## Andamento (2026-12-30)
- **Etapa 0: passou.** As 38 ações com pool que paga AERO deixam qualquer endereço negociar. As três regras de transferência são a mesma lista de bloqueio, comum às 38. O confisco existe para quem entrar em outra lista. Foram 8 consultas. Resultado: [`stage0.json`](../raw/processed/2026-12-30-aero-slipstream-lp/stage0.json).
- **Piloto: parou após 8 consultas.** O histórico está disponível, 6 de 6 blocos. O que falhou foi o relógio: o script supunha um bloco a cada 2 segundos, e a Base passou a um a cada 0,2 segundo. Pelas leituras, a mudança foi por volta de 05/11.
- **Consequência:** o período tem perto de 23 milhões de blocos, não 2,6 milhões. Pela minha estimativa, o teto de 15 mil consultas não garante a amostra mínima.
- **Nenhum resultado de LP foi visto.** A multa de saída, de 5 blocos, também passa a valer cerca de 1 segundo, e não 10.

### Correção aprovada pelo fundador, antes de novos dados
- **Relógio:** lido da própria rede e conferido em 8 blocos, com erro máximo de 2 segundos. Todos os prazos passam a ser contados em tempo, não em blocos.
- **Teto total: 25 mil consultas.** O piloto continua com até 400, contando as 8 já usadas.
- **Alvo: 450 posições por grupo,** em vez de 600. O mínimo de 300 não muda.
- **Trechos maiores:** o piloto testa buscas de até 100 mil blocos. Recusa por tamanho é erro comum, não bloqueio.
- **Ritmo:** mantido em 1 consulta por segundo, por prioridade de não tomar 429.
- **Busca cortada:** entradas e saídas do gauge só são lidas na abertura. Depois dela, só serviam ao diagnóstico de fim de semana.

### Segunda tentativa do piloto: HTTP 429 (2026-12-30)
- **O que passou:** relógio, com erro de até 0,8 segundo, e histórico, 6 de 6 blocos.
- **O que parou:** a primeira busca de eventos (`eth_getLogs`), num trecho de só 100 blocos, recebeu 429. As 34 consultas anteriores do teste passaram. Não repeti nem troquei de servidor.
- **Leitura provável, não confirmada:** o nó público restringe esse tipo de busca, e não o ritmo geral.
- **Mesmo sem o 429, não caberia.** A [documentação da Base](https://docs.base.org/base-chain/api-reference/ethereum-json-rpc-api/eth_getLogs.md) recomenda no máximo 2 mil blocos por busca. Seriam perto de 34 mil consultas só de eventos, contra o teto de 25 mil.
- **Uso:** 35 consultas ao todo, 27 delas no piloto. **Nenhum resultado de LP foi visto.**
