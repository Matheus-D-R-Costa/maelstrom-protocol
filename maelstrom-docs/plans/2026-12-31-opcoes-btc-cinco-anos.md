# Vender volatilidade de BTC: teste de cinco anos com dois braços

**Status:** **proposta, à espera da revisão do fundador** (2026-12-31). Ele autorizou escrever e publicar o plano, **sem coletar nada**. Só roda se a [porta D-058](2026-12-31-opcoes-derive-porta.md) terminar em quatro SEGUE.

> **Revisto em 31/12, antes de qualquer coleta,** com os quatro pontos do quinto cérebro trazidos pelo fundador e com o preço real das asas na Derive. **No mesmo dia entrou o braço B,** sem asas ([D-062](../DECISIONS.md)), também antes de qualquer coleta.

**Pergunta:** vender volatilidade de BTC rende **1% ao mês** depois de todos os custos? Testo duas formas:
- **Braço A:** vende compra + venda no dinheiro e compra asas de ±30%.
- **Braço B:** vende uma opção de cada lado, a cerca de 1 desvio do preço, **sem asas** (*strangle*).

## O que descobri antes de escrever
**Existe histórico gratuito de compra e venda, mas só do dia 1º de cada mês.**

| Fonte | O que dá de graça | Serve para |
|---|---|---|
| [Tardis](https://docs.tardis.dev/historical-data-details/deribit.md) | todas as opções da Deribit, com preço e quantidade de compra e venda, no dia 1º de cada mês, sem chave | preço de entrada |
| Deribit, API pública | preço do perp, funding e preço de liquidação | hedge e resultado |
| Tardis, outros dias | pago | não usar |

**Consequência:** a venda diária em parcelas **não pode ser reproduzida dia a dia** sem pagar. A saída é medir **uma parcela por mês, até 87**, abertas sempre no dia 1º. A média por parcela estima a média da escada, se o dia 1º não for especial. A queda máxima sai pior que na escada, porque concentra tudo numa data.

## O alerta novo: as asas custam o triplo do que supus
Medido nas três fotos de 31/12 da Derive, já em disco, vencimento 29/01:

| Asa | Volatilidade pedida | Eu tinha suposto |
|---|---:|---:|
| Venda (put) de 35.000 | **82%** | 56% |
| Compra (call) de 68.000 | 62% | 56% |

- **Custo das duas:** 0,81% do nocional, contra 0,28% na conta sem inclinação.
- **O ganho esperado cai de 1,06% para cerca de 0,57% ao mês,** se as asas pagarem só o valor teórico. Mesmo pagando 3 vezes isso, seria 0,86%.
- **A 0,57%, US$ 20 mil por mês exigem um Vault de uns US$ 20 milhões,** e não 11.
- **É um dia só, num mês agitado.** Não muda a regra, mas a expectativa agora está perto do corte de PARAR.
- **Há oferta:** de 4 a 10 BTC à venda no melhor preço de cada asa. Uma parcela diária de um Vault de US$ 10 milhões precisa de uns 6,5.

## Etapa 0: os dados servem? (até 16 consultas, sem calcular retorno)
Leio só os primeiros 10 minutos dos arquivos de 01/10/2019, 01/03/2020, 01/01/2022, 01/06/2024 e 01/12/2026, com no máximo 300 MB cada, sem guardar o arquivo inteiro.

**Até onde dá para voltar:** o Tardis grava as cotações de opções em tempo real [desde outubro de 2019](https://docs.tardis.dev/historical-data-details/deribit.md), e não desde março. São no máximo **87 parcelas**, e não 93. Não achei a data de início do arquivo de opções; a Etapa 0 descobre. **O período começa no primeiro dia testado que servir** (outubro de 2019, março de 2020 ou janeiro de 2022) e fica fixo antes de qualquer retorno.

- **SEGUE:** as datas de 2022 em diante têm compra e venda nas opções dos dois braços, e a Deribit devolve perp, funding e liquidação desde o início do período.
- **PARAR:** falta algum desses dados. **Não troco por preço de referência,** porque ele esconde o custo.

## A regra, fixa antes dos dados
Esta tabela é o braço A. O braço B usa tudo igual, menos o que está na seção seguinte.

| Item | Regra |
|---|---|
| Período | do início fixado na Etapa 0 até dezembro de 2026, 60 a 87 entradas, dia 1º, último preço até 00h10 UTC |
| Vencimento | o mais perto de 30 dias, entre 20 e 40 |
| Vende | 1 compra + 1 venda no preço de exercício mais perto do futuro, **ao preço de compra do livro** |
| Protege | compra as opções mais perto de 70% e 130% (tolerância de 5 pontos), **ao preço de venda do livro** |
| Tamanho | 1× o Vault, sem alavancar. Na escada real, 1/30 por dia |
| Hedge | perp de BTC a cada 8 horas, com a volatilidade da entrada; 5 bps por negócio, mais funding |
| Taxas | as da Derive: [0,03% do nocional por opção](https://docs.derive.xyz/integrators/trading/trading-fees.md), até 12,5% do prêmio |
| Saída | segura até o vencimento |
| Filtros | nenhum. O corte de volatilidade em 48 veio de dados já vistos |

**Entrada sem alguma das opções do braço:** o mês conta como faltante só para aquele braço. Mais de 10% de faltantes, INCONCLUSIVO para ele. A volatilidade no dinheiro exige as duas opções no dinheiro com compra e venda; sem elas, o mês falta nos dois.

## Braço B: o que muda
| Item | Regra |
|---|---|
| Volatilidade no dinheiro | média das quatro volatilidades implícitas (preço de compra e de venda, das duas opções no dinheiro) |
| Vende | a put mais perto de `futuro × exp(−vol × √prazo)` e a call mais perto de `futuro × exp(+vol × √prazo)`, prazo em anos, **ao preço de compra do livro**. Tolerância de 5 pontos do futuro |
| Protege | nada |
| Tamanho | 1× o Vault. **Só este tamanho recebe veredito** |

Na foto de 31/12, a regra escolhe a put de 44.000 e a call de 60.000 nas três fotos.

**Por que entra:** recebe a inclinação em vez de pagá-la: a put de 44.000 é comprada a 62% de volatilidade, contra 56% no dinheiro. Na [simulação do quinto cérebro](../raw/processed/2026-12-31-quinto-cerebro-derive-skew-e-portfolio-motores.md), rendeu de 0,82% a 1,04% ao mês, com Sharpe maior que o do braço A em quatro de cinco mundos. É simulação, não medição, e eu não a reproduzi.

**O preço disso é a cauda.** Refiz a conta de salto único no 12º dia, com os preços da foto, em % do Vault:

| Salto, com a volatilidade depois dele | Braço A | Braço B |
|---|---:|---:|
| −25%, a 100% | −13,1 | **−12,2** |
| −40%, a 150% | **−16,7** | −25,8 |
| −60%, a 180% | **−18,1** | −43,9 |
| +30%, a 90% | **−14,7** | −16,3 |
| +50%, a 120% | **−20,2** | −35,3 |
| +60%, a 120% | **−22,7** | −44,3 |

O parecer parou em +30%. **Acima disso, a perda do braço B continua crescendo; a do A quase para.** Um único salto de −40% ou de +50% o tira do SEGUE; o de +50% já é PARAR.

## Veredito
**Cada braço recebe o seu, com os mesmos cortes.** Como são duas chances de acertar, o intervalo passa de 95% para **97,5%** em cada um. Tudo em % do Vault por mês, antes da taxa de performance.

| Resultado | Condição |
|---|---|
| **SEGUE** | média ≥ 1,0%, intervalo de 97,5% acima de zero, as duas metades positivas, 2022 a 2026 positivo sozinho, queda máxima até 20% **e** média positiva no teste de estresse |
| **PARAR** | média < 0,5%, ou média negativa no estresse, ou queda máxima acima de 30% |
| **INCONCLUSIVO** | o resto |

- **Se os dois derem SEGUE,** avança só o de menor queda máxima diária. Nunca os dois somados.
- **Se um der SEGUE e o outro não,** vale o que passou, e o relatório mostra os dois no mesmo destaque.
- **Informativo, sem veredito:** o braço B a 0,65×, tamanho que quase iguala a perda do A no salto de −40%, e a diferença mês a mês entre os braços.
- **Não existe terceiro braço.** Nem outro desvio, nem asa só de um lado.
- **Queda máxima é diária, não só no vencimento.** É ela que dispara resgates, e o gestor tem até 14 dias para pagar. Como só há cotação no dia 1º, refaço o preço das opções de cada braço todo dia com o BTC do dia e a volatilidade da entrada, movida pela variação do índice de volatilidade da Deribit. Onde o índice não existir, uso a maior entre a volatilidade da entrada e a realizada em 7 dias. **É aproximação,** e o relatório mostra também a queda medida só nos vencimentos.
- **Março de 2020 e maio de 2021** aparecem em separado, se estiverem no período.
- **Estresse:** 1 ponto de vol pior em cada opção e hedge a 10 bps.
- **Contas separadas:** prêmio recebido, spread, taxas, custo do hedge de 8 horas, funding e custo das asas. Este último dividido em valor teórico e excesso pela inclinação.
- **Sempre relatar:** resultado sem asas, 5 piores meses, saltos de −40%, −25%, +30% e +50% no 12º dia, quanto do tamanho caberia na primeira oferta e o Vault necessário para US$ 20 mil por mês.
- **Nada muda depois de ver o resultado:** nem asas, nem prazo, nem horário. O resultado do braço A sem asas é informativo e não salva a regra.

### Se der INCONCLUSIVO
Decidido agora, para não negociar depois. Vale para cada braço em separado:

| Caso | Condição | O que acontece |
|---|---|---|
| **Peça de portfólio** | média ≥ 0,5%, estresse positivo e queda máxima até 20% | fica na reserva. Só avança para um teste ao vivo **sem dinheiro**, com aval próprio, e só junto de outro motor já aprovado |
| **Arquivo** | qualquer outro | encerra, sem testar variantes |

**Peça de portfólio não é SEGUE.** Hoje não há outro motor aprovado para somar com ela.

## O que este teste não resolve
1. **Pode errar por falta de amostra.** Com 60 parcelas e ganho real de 1,06%, a chance de o intervalo de 97,5% ficar acima de zero é de 52% a 69%. **Com 87, sobe para 69% a 85%.** Se o ganho real for 0,57%, cai muito nos dois casos. O segundo braço custou de 6 a 11 pontos ao primeiro. **E o corte de 1% pesa mais:** com o ganho simulado do braço B, perto de 0,9%, a média só passa de 1% em 31% a 42% das vezes. O corte não muda por isso.
2. **A expectativa já está em cima do corte.** O [estudo público](https://github.com/LeonB1501/crypto-variance-risk-premium) deu 1,3% sem asas; com o preço real das asas em 31/12, sobra cerca de 0,57%. **É provável que não chegue a 1%.**
3. **Não é confirmação independente.** O estudo usou a mesma época e a mesma bolsa. **SEGUE leva só a um teste ao vivo sem dinheiro.**
4. **A Deribit não é a Derive.** Se sobrarem consultas dentro do teto de 104 em 04/01, anoto a profundidade do perp da Derive, **depois** do relatório e sem tocar no script agendado. A das asas já vem nas fotos, sem custo.
5. **Captação.** A Derive fica com 10% da nossa taxa. A 1% ao mês, US$ 20 mil exigem **US$ 11,1 milhões**; os vaults de lá somam US$ 0,94 milhão.

## Colateral que rende: o que a documentação diz
Fonte: [descontos de margem](https://docs.derive.xyz/portfolio-margin-parameters.md) e [ativos aceitos](https://docs.derive.xyz/risk-universes.md), no grupo que negocia BTC e ETH. O desconto é a parte que não conta como margem.

| Ativo | Rende de onde | Desconto inicial / manutenção | Risco próprio |
|---|---|---:|---|
| USDC | juros de quem toma emprestado | nenhum | o menor |
| USDe | nada, sozinho | 20% / 15% | paridade |
| **sUSDe** | estratégia da Ethena | **30% / 20%** | **paridade, na mesma crise que nos machuca** |
| wstETH | staking de ETH | 10% / 8,6% | preço do ETH |
| weETH | staking e restaking de ETH | 23,5% / 15,6% | preço do ETH e paridade |
| LBTC | staking de BTC | 22,5% / 18,6% | preço do BTC e paridade |

- **Cabe na margem.** Na minha conta, a posição a 1× exige perto de 6% do Vault na abertura, antes dos adicionais. Mesmo 30% de desconto deixa folga.
- **Mas o ganho é pequeno perto do risco.** Com 5% ao ano, o sUSDe somaria 0,4% ao mês. **Uma perda de paridade de 10% apagaria dois anos desse rendimento.**
- **O USDC parado já pode render.** Pela [fórmula da Derive](https://docs.derive.xyz/interest-rate-model.md), até cerca de 3% ao ano com 80% do dinheiro emprestado. Não medi a taxa atual.
- **ETH e BTC em staking não são caixa:** exigem vender perp para tirar o preço. Vira outra estratégia.
- **Não confirmei** se um vault que recebe USDC pode trocar o caixa por sUSDe, nem os rendimentos de hoje.

**Recomendação:** o teste usa **só USDC, com rendimento zero**. Se a estratégia só passar com o sUSDe, ela não passou.

## Custo
Etapa 0: até 16 consultas. Teste: até 87 leituras no Tardis e até 180 na Deribit, tudo gratuito. Regra, script e testes vão para o repositório antes. D-050, v5b, v6 e gravador intocados.
