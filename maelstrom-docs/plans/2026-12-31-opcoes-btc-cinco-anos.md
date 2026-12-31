# Vender volatilidade de BTC com asas de ±30%: teste de cinco anos

**Status:** **proposta, à espera da revisão do fundador** (2026-12-31). Ele autorizou escrever e publicar o plano, **sem coletar nada**. Só roda se a [porta D-058](2026-12-31-opcoes-derive-porta.md) terminar em quatro SEGUE.

> **Revisto em 31/12, antes de qualquer coleta,** com os quatro pontos do quinto cérebro trazidos pelo fundador e com o preço real das asas na Derive.

**Pergunta:** vender compra + venda no dinheiro, protegidas por asas de ±30%, rende **1% ao mês** depois de todos os custos?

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

- **SEGUE:** as datas de 2022 em diante têm compra e venda nas quatro opções, e a Deribit devolve perp, funding e liquidação desde o início do período.
- **PARAR:** falta algum desses dados. **Não troco por preço de referência,** porque ele esconde o custo.

## A regra, fixa antes dos dados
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

**Entrada sem alguma das quatro opções:** o mês conta como faltante. Mais de 10% de faltantes, INCONCLUSIVO.

## Veredito
Tudo em % do Vault por mês, antes da taxa de performance.

| Resultado | Condição |
|---|---|
| **SEGUE** | média ≥ 1,0%, intervalo de 95% acima de zero, as duas metades positivas, 2022 a 2026 positivo sozinho, queda máxima até 20% **e** média positiva no teste de estresse |
| **PARAR** | média < 0,5%, ou média negativa no estresse, ou queda máxima acima de 30% |
| **INCONCLUSIVO** | o resto |

- **Queda máxima é diária, não só no vencimento.** É ela que dispara resgates, e o gestor tem até 14 dias para pagar. Como só há cotação no dia 1º, refaço o preço das quatro opções todo dia com o BTC do dia e a volatilidade da entrada, movida pela variação do índice de volatilidade da Deribit. Onde o índice não existir, uso a maior entre a volatilidade da entrada e a realizada em 7 dias. **É aproximação,** e o relatório mostra também a queda medida só nos vencimentos.
- **Março de 2020 e maio de 2021** aparecem em separado, se estiverem no período.
- **Estresse:** 1 ponto de vol pior em cada opção e hedge a 10 bps.
- **Contas separadas:** prêmio recebido, spread, taxas, custo do hedge de 8 horas, funding e custo das asas. Este último dividido em valor teórico e excesso pela inclinação.
- **Sempre relatar:** resultado sem asas, 5 piores meses, salto de ±30% logo após a entrada, quanto do tamanho caberia na primeira oferta e o Vault necessário para US$ 20 mil por mês.
- **Nada muda depois de ver o resultado:** nem asas, nem prazo, nem horário. O resultado sem asas é informativo e não salva a regra.

### Se der INCONCLUSIVO
Decidido agora, para não negociar depois:

| Caso | Condição | O que acontece |
|---|---|---|
| **Peça de portfólio** | média ≥ 0,5%, estresse positivo e queda máxima até 20% | fica na reserva. Só avança para um teste ao vivo **sem dinheiro**, com aval próprio, e só junto de outro motor já aprovado |
| **Arquivo** | qualquer outro | encerra, sem testar variantes |

**Peça de portfólio não é SEGUE.** Hoje não há outro motor aprovado para somar com ela.

## O que este teste não resolve
1. **Pode errar por falta de amostra.** Com 60 parcelas e ganho real de 1,06%, a chance de o intervalo ficar acima de zero é de 63% a 78%. **Com 87, sobe para 78% a 91%.** Se o ganho real for 0,57%, cai muito nos dois casos.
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
