# Reversão de curto prazo entre perps: teste offline (D-052)

**Status:** **executado: PARAR**; [relatório](../raw/processed/2026-12-30-hyperliquid-reversao-report.md). Aprovado integralmente pelo fundador em 2026-12-30. Script e testes publicados antes de qualquer retorno. Zero consultas; D-050, v5b, v6 e gravador intocados.

**Pergunta:** vender os perps que mais subiram em poucos dias e comprar os que mais caíram paga taxas, *funding* e derrapagem?

**Minha expectativa:** PARAR. O teste vale porque é gratuito e fecha a família.

## Os dados bastam?
Conferidos os 571 arquivos em disco contra os manifestos, sem diferença. Avaliação de 01/06/2023 a 21/12/2026.

| | Top 20 | Top 30 |
|---|---:|---:|
| Moedas que passaram pelo grupo | 116 | 148 |
| Delas, hoje delistadas | 15 | 25 |
| *Funding* sem coleta | **1,4%** | **26%** |
| Volume diário da última posição, mediana de 2026 | US$ 8,4 mi | US$ 5,0 mi |

- **Top 20 serve. Top 30 fica fora,** porque completar o *funding* exigiria consultas.
- As velas não têm buracos e incluem as 58 moedas delistadas.
- Só há preço de fechamento diário. Não dá para medir o caminho dentro do dia nem provar execução maker.

## O que já vimos nestes dados
Este teste **não é totalmente novo**. A M2 da [D-017](../raw/processed/2026-12-22-hyperliquid-momentum-oos-report.md) comprava as fortes e vendia as fracas, com janela de 14 dias e troca a cada 3. O inverso dela, antes dos custos:

- **Top 10:** perderia cerca de 94 pontos em quase quatro anos.
- **Top 20:** ganharia cerca de 8 pontos, contra uns 80 de custo taker.

As janelas de 3 e 5 dias não foram testadas, mas os meses são os mesmos. Por isso, passar aqui não aprova a estratégia.

## Regras
Duas, sem busca em grade:

| | Janela do sinal | Tempo na carteira |
|---|---:|---:|
| **R5** | 5 dias | 5 dias |
| **R3** | 3 dias | 3 dias |

- **Grupo:** Top 20 por volume dos 30 dias anteriores, refeito em cada decisão, com 30 dias de histórico.
- **Carteira:** compra as 5 que mais caíram e vende as 5 que mais subiram, pesos iguais, 50% do patrimônio em cada ponta. Sem alavancagem, *stop* ou filtro.
- **Datas de troca:** o capital se divide em 5 partes na R5 e 3 na R3, e uma delas troca por dia. Assim o resultado não depende do dia de início. Cada parte paga seu próprio custo.
- **Execução:** no fechamento do sinal. Repito com um dia de atraso.
- **Delistada:** sai no último fechamento e paga custo.
- ***Funding*:** o real. Dia faltante conta zero; repito cobrando 0,166% ao dia contra nós.

## Custos
Por lado, os mesmos dos testes anteriores:

| Cenário | Custo | R5, até | R3, até |
|---|---:|---:|---:|
| **Taker (oficial)** | 19,5 bps | 28% ao ano | 47% ao ano |
| Maker (hipótese) | 5 bps | 7% ao ano | 12% ao ano |
| Pessimista | 54,5 bps | 80% ao ano | 133% ao ano |

As colunas da direita supõem troca completa da carteira. Para a R5 render 15% ao ano com custo taker, as compradas teriam de superar as vendidas em cerca de **1,2% a cada cinco dias**.

## Critério
**PASSAR** se uma das regras cumprir tudo, no custo taker:

1. Retorno de pelo menos **15% ao ano** e Sharpe de pelo menos **1,0**.
2. Intervalo de 97,5% da média diária acima de zero, sorteando blocos de 20 dias. É 97,5%, e não 95%, porque são duas regras.
3. Pelo menos 3 dos 4 anos positivos, **e 2025–2026 somados positivos**.
4. Nenhuma moeda com mais de 50% do ganho.
5. Retorno ainda positivo com um dia de atraso.

**INCONCLUSIVO** se nenhuma passar no taker, mas uma cumprir os itens 2 a 5 no custo maker, com pelo menos 20% ao ano e Sharpe de 1,0. Também se cobrar o *funding* faltante contra nós mudar o veredito.

**PARAR** em qualquer outro caso.

- PASSAR só permite propor um acompanhamento em papel, com dados novos.
- PARAR encerra a reversão curta. Não testo outras janelas nem inverto o sinal, porque isso reabriria o momentum encerrado na D-018.

## Onde deve morrer
1. **Custo.** O giro é várias vezes o do momentum, que já perdeu para as taxas.
2. **Ponta vendida em alta forte.** Altcoins que disparam podem continuar subindo, e a perda não tem limite.
3. **Ponta comprada.** Moeda que caiu por fraude ou abandono não volta.
4. **Maker enganoso.** A ordem parada é executada mais quando o preço segue contra nós. O custo de 5 bps ignora isso.

## Tamanho
Com até 1% do volume diário da 20ª moeda, caberiam uns **US$ 4 milhões**. Para chegar a US$ 20 mil por mês com 20% de taxa de performance, esse cofre teria de render cerca de **29% ao ano**. Com 15%, precisaria de US$ 8 milhões. Informativo, não entra no critério.

## Execução, se aprovado
Script e testes simulados publicados antes do cálculo, reaproveitando os dados e o código existentes. Depois, resultado, conferência independente, relatório, commit e push.

## Detalhes do script, fixados antes do cálculo
Código em `tools/hyperliquid/reversal.py`, com 9 testes simulados.

- **Partes independentes:** cada uma cresce com o próprio resultado, sem transferências entre elas. Fica em caixa até sua primeira troca.
- **Primeira decisão:** fechamento de 31/05/2023. A carteira é vendida, com custo, no último dia.
- **2023** conta como um dos quatro anos, mesmo começando em junho.
- **Item 4:** ganho da maior moeda, já com custos, dividido pelo ganho total.
- **Item 5 na rota maker:** o atraso também é medido com custo maker.
- **Intervalo:** 5.000 sorteios de blocos de 20 dias, com semente fixa.
