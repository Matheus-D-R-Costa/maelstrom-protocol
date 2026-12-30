# LP só com SOL na Meteora: a escolha da moeda vira regra? (D-045)

**Status:** **quatro pontos e piloto aprovados pelo fundador em 2026-12-30**, com até 200 consultas à Meteora e nenhuma à Solana. **O piloto parou (mesmo dia):** a API recusa mais de 100 a 143 velas por resposta, e o script pediu 300; repetido com até 100 velas e os mesmos critérios, **passou nas quatro checagens**. **Etapa 1 concluída no mesmo dia: PARAR**; ver o [relatório](../raw/processed/2026-12-30-meteora-moeda-etapa1-report.md). Dezembro e janeiro não serão usados. v5b, v6 e gravador intocados.

**Script do piloto:** [`coin.py`](../../tools/meteora/coin.py), com [testes](../../tools/meteora/test_coin.py), publicado antes da primeira consulta.

**Script da Etapa 1:** [`coin_rule.py`](../../tools/meteora/coin_rule.py), com [testes](../../tools/meteora/test_coin_rule.py), aprovado e publicado antes da coleta. Detalhes fixados nele:
- os terços usam o peso de cada posição na amostra, e valor igual ao corte fica na faixa de baixo;
- a diluição de pior caso é 1 − 1 ÷ 1,1, ou 9,1%;
- a comparação de fora usa só posições em que a variável existe;
- os cortes são publicados em arquivo próprio antes de qualquer retorno.

**Pergunta:** uma regra simples, conhecida **antes** da entrada, separa as moedas em que esses LPs ganham? E sobra ganho suficiente para nós?

**Origem:** na [Etapa 1 da D-044](../raw/processed/2026-12-30-meteora-persistencia-report.md), cerca de metade da vantagem das boas carteiras pareceu vir da moeda e do dia, com muita incerteza. A cópia de carteiras foi encerrada.

**Um PARAR encerra esta linha de vez:** nenhum outro filtro simples de uma hora, variável ou combinação será testado. Encerrar a Meteora inteira ou avaliar o que ficou de fora, como a política de saída, fica para o fundador decidir depois de ver a tabela completa.

## Primeiro, o tamanho
Contas com dados já salvos. O SOL valia **US$ 58,79** na última leitura do projeto, em 28/12; assim, US$ 20 mil por mês são cerca de **340 SOL**.

| Mercado inteiro de LPs só com SOL | Outubro e novembro | Dezembro |
|---|---|---|
| Depósitos por mês (giro) | 5,1 milhões de SOL | 2,8 milhões |
| Ganho líquido somado de todos | 7,5 mil SOL por mês | 10,9 mil |
| **Nossa parte com 10% de tudo, sem diluição** | 750 SOL | 1.090 SOL |
| **Idem, no pior caso de diluição** | **150 SOL** | **750 SOL** |

- **Entrar em tudo não basta.** Em outubro e novembro, 10% do mercado inteiro não pagaria a meta no pior caso. A regra precisa ser melhor que a média **e** continuar grande.
- **Como Vault é bem mais difícil.** Os 340 SOL valem se o ganho for todo nosso. Se recebermos só 20% do lucro de terceiros, o Vault precisaria ganhar 1.700 SOL por mês: de 16% a 23% do ganho somado de todo o mercado.

**Régua de tamanho:** com 10% dos depósitos da regra e o pior caso de diluição, nossa parte precisa ser de **≥ 340 SOL por mês**. Abaixo disso, PARAR, mesmo com retorno positivo.

## Qual amostra usar
O mais limpo é combinar as duas ideias do fundador:

| Etapa | Período | Papel |
|---|---|---|
| **1** | outubro e novembro | propor **uma** regra |
| **2** | 01 a 21/12 | testar essa única regra, sem ajuste |
| **3** | **05 a 18/01** | confirmação em dados que ainda não existem |

- **Dezembro não é totalmente cego.** Já vimos o resultado geral, por semana e por moeda. Mas idade, volume e movimento de preço nunca foram ligados ao resultado. É um bom filtro, não a prova final.
- **Janeiro é a prova.** Só acontece se dezembro passar. A leitura fica para depois de 25/01, com 7 dias para as posições fecharem.
- **Natal e Ano-Novo ficam fora:** nada aberto entre 22/12 e 04/01 entra.

## Três variáveis, nove candidatas
Cada uma usa só velas de 5 minutos **já fechadas** antes da entrada.

| Variável | Medida |
|---|---|
| **Idade do pool** | tempo entre a criação do pool e a entrada |
| **Volume** | volume do pool na hora anterior |
| **Movimento de preço** | variação do preço na hora anterior |

- **Três faixas por variável:** baixa, média e alta, com um terço das posições de outubro e novembro em cada. Os cortes são calculados e gravados **antes** de olhar retorno e valem iguais em dezembro e janeiro.
- **Nove candidatas, sem combinação entre elas.** Combinar daria dezenas de chances de achar padrão por acaso.
- **TVL fica fora:** a [API da Meteora](https://docs.meteora.ag/api-reference/dlmm/pools/historical-volume) documenta histórico de volume e taxas, mas não de TVL. Usar o valor de hoje contaria o futuro.
- **Idade é do pool, não da moeda.** Uma moeda antiga pode ter pool novo.
- **Pool com menos de uma hora:** usa o que existir desde a criação. Sem nenhuma vela fechada, a posição só entra na variável de idade.

## Como o resultado é medido
- **Posições, pesos e elegibilidade:** iguais aos da D-041 à D-043.
- **Retorno da regra:** resultado, menos 9% das taxas (nossa entrada com 10% no pior caso), menos 0,005 SOL de rede e menos 1% da memecoin que voltou, dividido pelos depósitos.
- **Vantagem:** retorno das posições dentro da regra menos o das que ficaram fora.
- **Intervalos de 95% de dois jeitos:** reamostrando carteiras e reamostrando moedas, com 10 mil repetições. **Vale o pior.** Em dezembro, uma única moeda trouxe 33% do ganho.
- **Sem os extremos:** resultado sem as 5 carteiras que mais contribuem e sem as 5 moedas que mais contribuem. Na D-044, essa checagem veio tarde demais; aqui ela faz parte da regra.

## Regras
### Etapa 1: outubro e novembro propõem
Uma candidata só serve se cumprir **tudo**:
- ≥ 30 carteiras e ≥ 50 moedas;
- retorno > 0 e vantagem > 0;
- retorno > 0 sem as 5 melhores carteiras, e também sem as 5 melhores moedas;
- nossa parte ≥ 340 SOL por mês.

**Nenhuma serve: PARAR,** sem gastar dezembro. Se mais de uma servir, vai a que tiver o maior limite inferior do intervalo. As nove são publicadas, inclusive as que falharem.

**Colunas informativas, sem efeito no veredito,** pedidas pelo fundador antes de qualquer retorno: nossa parte em SOL por mês também com **diluição moderada (−3% das taxas)** e **sem diluição**. Mostram se uma candidata falhou por falta de sinal ou só pela hipótese de pior caso. Os 3% são um cenário, não uma medição. Valem também na Etapa 2.

### Etapa 2: dezembro testa a escolhida
| Ordem | Veredito | Condição |
|---|---|---|
| 1 | **INCONCLUSIVO** | < 30 carteiras ou < 50 moedas |
| 2 | **PARAR** | retorno ≤ 0, vantagem ≤ 0 ou nossa parte < 340 SOL por mês |
| 3 | **PASSA PARA JANEIRO** | os dois intervalos acima de zero; retorno > 0 sem as 5 melhores carteiras e sem as 5 melhores moedas; vantagem > 0 em ≥ 90% das reamostragens, dos dois jeitos |
| 4 | **INCONCLUSIVO** | o resto; a decisão volta ao fundador |

**Trava de dados, nas duas etapas:** a variável precisa existir para ≥ 90% dos depósitos. Se a escolhida falhar nisso em dezembro, INCONCLUSIVO.

### Etapa 3: janeiro confirma
Mesma regra e mesmas condições da Etapa 2, com amostra nova de blocos. O tamanho e os limites da coleta serão submetidos antes.

**Cenário de mercado mais fraco:** os três períodos usam a mesma régua de 340 SOL. Ela não será recalculada se o preço do SOL mudar; o relatório informará o valor em dólar do dia.

## Coleta
Só leitura, API da Meteora, desta máquina. Até 3 consultas por segundo, uma conexão. **Nenhuma consulta à Solana nas Etapas 1 e 2.**

| Parte | O que lê | Teto |
|---|---|---|
| **Piloto** | 40 pools de outubro e novembro | 200 consultas |
| **Etapa 1** | 1.622 pools e suas velas, até 100 por resposta | 10 mil (eram 9 mil) |
| **Etapa 2** | cerca de 1.070 pools e suas velas | 6 mil |

HTTP 401, 403 ou 429: tudo para e eu aviso.

### O piloto precisa provar
1. **Velas antigas existem:** ≥ 90% dos 40 pools, incluindo os mortos, devolvem velas de 5 minutos do dia da entrada.
2. **O preço bate:** em ≥ 90% das posições conferidas, o topo da faixa fica dentro da vela da entrada ou a até 10% dela. Posição só com SOL começa no preço do momento ou abaixo, então falhas podem ser legítimas; se passarem de 10%, paro e aviso.
3. **A unidade do volume é conhecida.** A documentação não informa. Confiro contra o volume acumulado do pool.
4. **O tamanho máximo da resposta** permite cumprir os tetos.

Se algo falhar, paro antes da Etapa 1. O piloto não calcula retorno.

**Pool das posições de dezembro:** a D-043 não salvou esse campo. O registro de consultas guarda o pool e o começo do endereço da carteira; com a moeda e a taxa base, dá para religar. Posição que servir em mais de um pool fica sem par e conta contra os 90%.

## Chances e limites
- **Só um efeito forte passa.** Com um terço da amostra de dezembro, estimo por alto que o retorno precise ficar perto de +0,45%, já diluído, para ter metade das chances de o intervalo ficar acima de zero. O mercado inteiro deu +0,27% nessa conta.
- **O desfecho mais provável é PARAR ou INCONCLUSIVO.** O teste vale porque é barato e encerra a dúvida.
- **Mede o LP médio na moeda escolhida, não um robô.** O resultado inclui as faixas e saídas de quem já opera. Mesmo confirmado em janeiro, faltaria testar uma regra fixa de faixa e saída antes de falar em robô ou capital.
- **10% dos depósitos é uma hipótese otimista de alcance.** A diluição é de pior caso, mas a entrada de tanto capital também pode mudar o comportamento dos outros.
- **Nenhum corte, variável ou régua muda depois de ver resultado.**

## Pontos para o fundador revisar
1. **Régua de 340 SOL por mês** para nós, com 10% dos depósitos. Se o objetivo for viver de taxa de Vault, ela teria de ser cerca de cinco vezes maior.
2. **Três variáveis, sem TVL e sem combinações.**
3. **Janeiro de 05 a 18,** só se dezembro passar.
4. **PARAR em qualquer etapa encerra a linha de filtros simples de uma hora.** Ajustado pelo fundador antes de qualquer retorno; antes, encerrava a Meteora.

## Execução, depois do ok
1. Script e testes publicados; piloto; **parar e avisar**.
2. Com o piloto aprovado: Etapa 1. Se nenhuma candidata servir, encerra.
3. Se uma servir, a regra escolhida é publicada antes de a Etapa 2 começar.
