# Vender volatilidade de BTC com asas de ±30%: teste de cinco anos

**Status:** **proposta, à espera da revisão do fundador** (2026-12-31). Ele autorizou escrever e publicar o plano, **sem coletar nada**. Só roda se a [porta D-058](2026-12-31-opcoes-derive-porta.md) terminar em quatro SEGUE.

**Pergunta:** vender compra + venda no dinheiro, protegidas por asas de ±30%, rende **1% ao mês** depois de todos os custos?

## O que descobri antes de escrever
**Existe histórico gratuito de compra e venda, mas só do dia 1º de cada mês.**

| Fonte | O que dá de graça | Serve para |
|---|---|---|
| [Tardis](https://docs.tardis.dev/historical-data-details/deribit.md) | todas as opções da Deribit, com preço e quantidade de compra e venda, no dia 1º de cada mês, sem chave | preço de entrada |
| Deribit, API pública | preço do perp, funding e preço de liquidação | hedge e resultado |
| Tardis, outros dias | pago | não usar |

**Consequência:** a venda diária em parcelas **não pode ser reproduzida dia a dia** sem pagar. A saída é medir **60 parcelas, uma por mês**, abertas sempre no dia 1º. A média por parcela estima a média da escada, se o dia 1º não for especial. A queda máxima sai pior que na escada, porque concentra tudo numa data.

## Etapa 0: os dados servem? (até 12 consultas, sem calcular retorno)
Leio só os primeiros 10 minutos dos arquivos de 01/01/2022, 01/06/2024 e 01/12/2026, com no máximo 300 MB cada, sem guardar o arquivo inteiro.

- **SEGUE:** as três datas têm compra e venda nas quatro opções, e a Deribit devolve perp, funding e liquidação desde janeiro de 2022.
- **PARAR:** falta algum desses dados. **Não troco por preço de referência,** porque ele esconde o custo.

## A regra, fixa antes dos dados
| Item | Regra |
|---|---|
| Período | 60 entradas, de janeiro de 2022 a dezembro de 2026, dia 1º, último preço até 00h10 UTC |
| Vencimento | o mais perto de 30 dias, entre 20 e 40 |
| Vende | 1 compra + 1 venda no preço de exercício mais perto do futuro, **ao preço de compra do livro** |
| Protege | compra as opções mais perto de 70% e 130% (tolerância de 5 pontos), **ao preço de venda do livro** |
| Tamanho | 1× o Vault, sem alavancar. Na escada real, 1/30 por dia |
| Hedge | perp de BTC a cada 8 horas, com a volatilidade da entrada; 5 bps por negócio, mais funding |
| Taxas | as da Derive: [0,03% do nocional por opção](https://docs.derive.xyz/integrators/trading/trading-fees.md), até 12,5% do prêmio |
| Saída | segura até o vencimento |
| Filtros | nenhum. O corte de volatilidade em 48 veio de dados já vistos |

**Entrada sem alguma das quatro opções:** o mês conta como faltante. Mais de 6 faltantes, INCONCLUSIVO.

## Veredito
Tudo em % do Vault por mês, antes da taxa de performance.

| Resultado | Condição |
|---|---|
| **SEGUE** | média ≥ 1,0%, intervalo de 95% acima de zero, as duas metades positivas, queda máxima até 20% **e** média positiva no teste de estresse |
| **PARAR** | média < 0,5%, ou média negativa no estresse, ou queda máxima acima de 30% |
| **INCONCLUSIVO** | o resto |

- **Estresse:** 1 ponto de vol pior em cada opção e hedge a 10 bps.
- **Sempre relatar:** resultado sem asas, 5 piores meses, salto de ±30% logo após a entrada, quanto do tamanho caberia na primeira oferta e o Vault necessário para US$ 20 mil por mês.
- **Nada muda depois de ver o resultado:** nem asas, nem prazo, nem horário.

## O que este teste não resolve
1. **Pode errar por falta de amostra.** Com oscilação de 3% a 3,6% ao mês, a margem é de ±0,8 a ±0,9 ponto. **Mesmo que o ganho real seja de 1,06%, a chance de o intervalo ficar acima de zero é de só 60% a 80%.**
2. **A expectativa já está em cima do corte.** O [estudo público](https://github.com/LeonB1501/crypto-variance-risk-premium) deu 1,3% sem asas; pela minha conta, sobram 1,06% com elas. É aproximação, sem diferença de volatilidade entre as opções.
3. **Não é confirmação independente.** O estudo usou a mesma época e a mesma bolsa. **SEGUE leva só a um teste ao vivo sem dinheiro.**
4. **A Deribit não é a Derive.** Falta medir quem vende as asas na Derive.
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
Etapa 0: até 12 consultas. Teste: cerca de 60 leituras no Tardis e até 120 na Deribit, tudo gratuito. Regra, script e testes vão para o repositório antes. D-050, v5b, v6 e gravador intocados.
