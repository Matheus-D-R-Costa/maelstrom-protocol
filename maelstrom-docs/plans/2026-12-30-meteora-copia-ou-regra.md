# LP só com SOL na Meteora: dá para capturar o ganho? (D-044)

**Status:** **quatro pontos e Etapa 1 aprovados pelo fundador em 2026-12-30**, com zero consultas e parada no relatório. **Etapa 1 concluída no mesmo dia: VALE COLETAR, por pouco**; o agente não recomenda a Etapa 2 como está. Ver o [relatório](../raw/processed/2026-12-30-meteora-persistencia-report.md). **Etapas 2 e 3 canceladas pelo fundador no mesmo dia:** a cópia de carteiras está encerrada. A frente segue na [escolha de moeda](2026-12-30-meteora-escolha-de-moeda.md). v5b, v6 e gravador intocados.

**Script da Etapa 1:** [`persist.py`](../../tools/meteora/persist.py), com [testes](../../tools/meteora/test_persist.py), publicado antes de calcular qualquer retorno.

**Pergunta:** o ganho [confirmado em dezembro](../raw/processed/2026-12-29-meteora-confirmacao-report.md) pode ser capturado por nós, copiando com atraso carteiras escolhidas só pelo passado, ou com uma regra própria de pool e faixa?

**Por que agora:** 20 das 323 carteiras trouxeram 92% do ganho. Um robô genérico ficaria perto de zero.

## Três etapas, cada uma com autorização própria
| Etapa | O que faz | Consultas |
|---|---|---|
| **1. Dados em disco** | as boas carteiras continuam boas? É a carteira ou a regra? A cópia cabe na margem? | **zero** |
| **2. Cópia simulada em dezembro** | carteiras escolhidas por outubro e novembro, copiadas em dezembro com atraso | até cerca de 10 mil na Meteora; Solana definida após um piloto |
| **3. Período novo** | lista congelada com dados até 21/12, testada em posições abertas a partir de 22/12 | definida depois |

Só a Etapa 1 tem regra completa aqui. A Etapa 2 tem o desenho e os parâmetros principais; os detalhes da simulação serão fechados depois da Etapa 1 e antes de qualquer coleta.

## A margem é curta
Contas com números já publicados:

- **Folga total:** as taxas renderam 1,31% e o líquido foi 0,39%. Se perdermos **30% das taxas**, somando atraso e diluição, o ganho zera.
- **Diluição no pior caso:** se a carteira copiada fosse o único LP da faixa, entrar com 10% do depósito dela tiraria 9% das taxas (−0,12 ponto). Com 25%, seriam 20% (−0,26 ponto).
- **Rede contra tamanho:** o custo é fixo por posição. A 0,002 SOL, uma cópia de 2 SOL perde 0,10%; uma de 0,35 SOL, que é 10% do depósito mediano, perde 0,57% e já não fecha.

**É uma pinça:** cópia grande dilui, cópia pequena não paga a rede. Por isso, a conta de cópia usa posições de **20 SOL ou mais**, com cópia de 10%.

**Tamanho do negócio, só como ordem de grandeza:** a amostra sugere cerca de 243 mil posições elegíveis em 21 dias, com média perto de 8 SOL. Copiar 10% de **todas**, sem perda nenhuma, daria cerca de 1.100 SOL por mês. A carteira selecionada e as perdas reais deixam só uma parte disso. Nenhuma etapa promete US$ 20 mil por mês; a Etapa 2 terá de estimar quanto sobra.

## Etapa 1: dados em disco, sem consultas
130.614 posições de 621 carteiras; 66 aparecem nos dois períodos.

### Já visto antes da regra
- **Outubro → novembro:** as 20 melhores de outubro renderam +0,24% em novembro; as que ganhavam em outubro (grupo G2), +0,32%.
- **Carteiras repetidas em dezembro:** as 34 que ganhavam antes, +0,30%; as 32 que perdiam, +0,05%. **Os intervalos se sobrepõem:** é pista, não persistência provada.
- **Recortes de dezembro:** profundidade, taxa base e depósito, um de cada vez.
- **Nunca calculado:** primeira parte de dezembro contra a segunda. **É a divisão que decide.**
- **Para este plano,** olhei só campos, contagens, durações e tamanhos. Nenhum retorno.

### Divisões no tempo
| Divisão | Passado | Futuro | Papel |
|---|---|---|---|
| **B** | 01 a 10/12 | 11 a 21/12 | **decide** |
| A | outubro | novembro | apoio, porque parte já foi vista |

- **Passado:** posições abertas e fechadas antes do corte. **Futuro:** abertas depois dele. As que cruzam o corte ficam fora.
- **Quem entra:** carteiras com ≥ 10 posições no passado e **duração mediana ≥ 10 minutos no passado**.
- **Ganhadora ou perdedora:** retorno líquido do passado acima de zero, ou não. Pesos e custos iguais aos da D-043, com rede de 0,005 SOL.

**O filtro de duração usa a história da carteira, não a da posição.** No momento da cópia não dá para saber quanto a posição vai durar; filtrar por isso usaria o futuro. Em dezembro, 40% das posições fecharam em menos de 10 minutos. O corte de 10 minutos foi escolhido só por contagens: na divisão B, 147 carteiras com futuro passam, e 83 são rápidas demais. O relatório mostra também 5, 30 e 60 minutos e o grupo rápido, sem efeito na regra.

### Pergunta 1: as boas continuam boas?
Na divisão B, mede no futuro o líquido das ganhadoras, o das perdedoras e a diferença, com 10 mil reamostragens de carteiras.

### Pergunta 2: a cópia cabe na margem?
Nas ganhadoras das duas divisões, só posições futuras de ≥ 20 SOL:

- **Taxas da cópia por SOL:** as da carteira × depósito ÷ (depósito + cópia). É o pior caso de concorrência na faixa.
- **Cópia:** 10% do depósito. 5% e 25% são informativos.
- **Rede:** 0,002 SOL por cópia. A média medida em posições grandes foi 0,0019. Mostro também 0,005.
- **Venda:** 1% da memecoin.
- **Ainda sem atraso.** O número final desta etapa é quanto o atraso pode custar antes de zerar o ganho.
- **Poucos casos:** 31 e 35 carteiras têm esse perfil nas duas divisões, antes de separar as ganhadoras. Com menos de 30 ganhadoras, a resposta é "amostra insuficiente".

### Pergunta 3: é a carteira ou a regra?
Compara ganhadoras e perdedoras no futuro, de três formas:

| Comparação | Se a vantagem sumir aqui |
|---|---|
| **Mesmos parâmetros:** profundidade × taxa base × depósito | vinha dos parâmetros; um robô próprio poderia repetir |
| **Mesma moeda no mesmo dia** | vinha da escolha da moeda; falta achar uma regra observável para ela |
| **Moeda, dia e parâmetros iguais** | se **não** sumir, sobra o momento de entrar e sair; o caminho mais direto seria copiar |

Mais de 90% das posições têm outras carteiras da amostra na mesma moeda e no mesmo dia, então a comparação é viável.

**Robô por regra:** escolho em outubro e novembro a melhor combinação de profundidade (< 15%, 15–40%, > 40%) e taxa base (1–2%, 2–5%, ≥ 5%), pelo limite inferior do intervalo e com ≥ 30 carteiras. Depois aplico só essa em dezembro e comparo com a média geral. Não é um teste limpo, porque recortes de dezembro já foram vistos.

**O que o disco não responde:** idade da moeda, volume e preço antes da entrada não foram salvos. Se a vantagem vier da moeda, a regra exigirá uma coleta pequena. O momento de saída também não vira regra aqui, porque só conhecemos a duração depois que ela aconteceu.

### Regra da Etapa 1
| Ordem | Resultado | Condição |
|---|---|---|
| 1 | **INCONCLUSIVO** | menos de 30 ganhadoras ou 30 perdedoras com futuro na divisão B |
| 2 | **PARAR a cópia** | na divisão B, líquido das ganhadoras ≤ 0 ou diferença para as perdedoras ≤ 0; ou, com amostra suficiente, cópia de 10% ≤ 0 |
| 3 | **VALE COLETAR** | líquido das ganhadoras > 0 e diferença > 0 em ≥ 80% das reamostragens; na divisão A, diferença > 0; e cópia de 10% > 0 com amostra suficiente |
| 4 | **INCONCLUSIVO** | o resto; a decisão volta ao fundador |

**Detalhes fixados no script, antes do resultado:**
- **Os 80%** exigem, na mesma reamostragem, ganhadoras acima de zero **e** acima das perdedoras. É a leitura mais dura.
- **Pergunta 2:** as duas divisões são somadas com os pesos de cada amostra. Carteira que aparece nas duas conta uma vez. Uma linha com ≥ 10 SOL, pedida pelo fundador, é só informativa.
- **Pergunta 3:** a diferença é medida dentro de cada grupo de posições iguais, com o peso dos depósitos das ganhadoras e 2 mil reamostragens. O relatório diz quanto dos depósitos teve par para comparar. Faixas de depósito: 1–5, 5–20 e ≥ 20 SOL.

- **A Pergunta 3 não muda o veredito;** ela indica o caminho. Se a cópia parar e a regra própria parecer boa, isso vira outro plano, não um PASSAR.
- **É uma triagem, não uma prova.** Sem persistência real, a exigência de 80% ainda deixaria passar por acaso cerca de 1 em cada 5 vezes. Com vantagem real parecida com a das repetidas, estimo por alto que passaria só em metade das vezes.
- **Nenhum corte muda depois do resultado.**

## Etapa 2: cópia simulada em dezembro (desenho)
**Não é preciso esperar janeiro.** Das 364 carteiras de outubro e novembro, 298 nunca tiveram dezembro lido.

- **Escolha:** só com outubro e novembro, com os critérios da Etapa 1. A lista é publicada antes da coleta.
- **Quem é lido:** todas as que passam nos critérios (cerca de 187 no máximo), ganhadoras e perdedoras, **incluindo as já lidas**. Deixar de fora as que pararam ou as que já vimos distorceria o resultado.
- **Atraso:** **30 segundos** para entrar e para sair decide; 10 segundos e 2 minutos são informativos.
- **Fonte do atraso:** as [velas da Meteora](https://docs.meteora.ag/api-reference/dlmm/pools/ohlcv) têm no mínimo 5 minutos, grossas demais. A ideia é ler na Solana as trocas do pool nos segundos após a entrada e a saída, em cerca de 200 posições sorteadas entre as ganhadoras.
- **Entrada:** só nas faixas que ainda aceitam só SOL ao preço do momento.
- **Saída:** pelo preço depois do atraso. É onde uma queda rápida mais machuca.
- **Diluição medida:** as taxas do pool durante a posição, divididas pelas taxas da carteira, dão uma estimativa da liquidez que dividia a faixa. Só vale se passar no piloto; se falhar, fica o pior caso da Etapa 1.
- **Limite nosso:** no máximo 10% do depósito copiado. Posições abaixo de 20 SOL não são copiadas.
- **Piloto antes:** 10 posições de outubro ou novembro. Com atraso zero, a simulação precisa reproduzir a saída real de ≥ 9 delas, com erro de até 1% do depósito. Se falhar, para e avisa.
- **Régua:** líquido da cópia com intervalo de 95% acima de zero, e também acima de zero sem as 5 melhores carteiras. O relatório estima quantos SOL por mês isso renderia.

**Risco conhecido:** com 20 SOL ou mais e duração ≥ 10 minutos, há só cerca de 35 carteiras na lista antiga. A Etapa 2 pode terminar INCONCLUSIVA por falta de casos. A Etapa 1 mostrará isso antes de gastar consultas.

## O que nem a Etapa 2 prova
- **Execução real:** transação recusada, disputa por prioridade e falha do robô não aparecem na simulação.
- **Reação:** as carteiras podem mudar de comportamento ou de endereço ao serem copiadas.
- **Vault:** depender de poucas carteiras de terceiros é um risco próprio do produto.

## Pontos para o fundador revisar
1. **Atraso principal de 30 segundos** ou outro.
2. **Cópia de 10%, só em posições de ≥ 20 SOL,** que deixa de fora a maioria das posições.
3. **Rede de 0,002 SOL por cópia,** abaixo do piso de 0,005 usado até aqui, porque agora há medição.
4. **Duração mediana mínima de 10 minutos** no histórico da carteira.

## Execução da Etapa 1, depois do ok
1. Script e testes com dados simulados, publicados antes de calcular qualquer retorno.
2. Rodar uma vez, conferir por código separado e publicar o relatório.
3. **Parar.** Nenhuma consulta é feita, e a Etapa 2 depende de nova autorização.
