# Quinto cérebro — inclinação da Derive e portfólio de motores

**31/12/2026 · Parecer independente, terceira rodada, a pedido do fundador.** Base: [plano de cinco anos revisto](../../plans/2026-12-31-opcoes-btc-cinco-anos.md), [resultado da porta D-058](2026-12-31-opcoes-derive-report.md), as três fotos da Derive já em disco e o [parecer anterior](2026-12-31-quinto-cerebro-motores-fora-da-caixa.md). Nenhuma API de mercado, RPC ou OCI foi consultada. Li três páginas de documentação (Hyperliquid e Derive, no fim). Tudo aqui é sugestão: não altera decisão selada, plano, D-050 nem D-058.

**Como ler os números:**

- **Preços:** são os de compra e venda reais da foto 3 de 31/12 (vencimento 29/01, futuro a 51.020). É um dia só, num mês agitado.
- **Retornos e Sharpe:** saem de simulação minha, com hedge a cada 8 horas a 5 bps e taxas da Derive. Cada mundo simulado foi ajustado para o *straddle* sem asas render os 1,3% ao mês do estudo público, que ninguém reproduziu. São implicações de suposições, e não medições.
- **Meses históricos de BTC:** citados de memória, a conferir.

## Resposta em uma página

1. **Existe estrutura melhor que *straddle* + asas de ±30%:** o *strangle* fora do dinheiro, sem asas (vender a put e a call a cerca de 1 desvio). Nos cinco mundos que simulei, ele teve Sharpe maior que o do plano em quatro, empatou em um e teve cauda comum menor em todos.
2. **Vender só calls morre.** A trava de call rendeu de −0,05% a +0,28% ao mês. A alta é o lado em que o BTC mais salta.
3. **Nenhuma estrutura cria excesso.** O melhor Sharpe chega a 1,5 no mundo calmo e fica entre 0,5 e 1,2 nos mundos com saltos. O prêmio de volatilidade é o pagamento pelo risco de salto; as asas de ±30% consomem cerca de metade dele.
4. **Portfólio:** três motores de Sharpe 1,15 dão de 1,3 a 2,0 combinados, conforme a correlação. A margem não se soma entre praças.
5. **O que muda a conta é quem fica com o lucro.** O fundador recebe 18% num vault da Derive, 10% num vault nativo da Hyperliquid e 100% em banca própria. Um motor leve de US$ 20 mil por mês em banca própria bate a meta sozinho.
6. **Motor novo e descorrelacionado, na régua de US$ 20–40 mil: não achei nenhum.** Achei um complemento que divide margem com a Derive (responder a cotações privadas), e ele é melhoria do mesmo motor.

## Parte 1 — A inclinação e as estruturas

### O que a foto mostra

| Opção | Distância do futuro | Volatilidade pedida | Preço pedido (% do futuro) |
|---|---:|---:|---:|
| Put 30.000 | −41% | 97% | 0,20% |
| Put 35.000 | −31% | 82% | 0,40% |
| Put 40.000 | −22% | 70% | 0,88% |
| Put 44.000 | −14% | 63% | 1,82% |
| No dinheiro, 52.000 | +2% | 56% | — |
| Call 60.000 | +18% | 57% | 1,41% |
| Call 68.000 | +33% | 62% | 0,40% |
| Call 70.000 | +37% | 63% | 0,31% |

- **A put de 44.000 paga 62% a quem vende.** São 6 pontos de inclinação recebidos, em vez de pagos.
- **A asa de call é barata** perto da de put: mesma distância, 62% contra 82%.
- **O dinheiro está barato contra o passado recente:** 56%, quando a realizada em 30 dias chegou a uns 86 em dezembro, segundo a porta.

### A conta fria

Resultado em % do Vault por mês, a 1× o nocional, com hedge. "Calmo" é o mundo ajustado aos momentos do estudo (sem saltos, volatilidade incerta). "Queda" tem saltos para baixo com 2,7% de meses abaixo de −30%, perto do que lembro da história.

| Estrutura | Média, 5 mundos | Sharpe, 5 mundos | Média / Sharpe, calmo | Média / Sharpe, queda | Pior 1%, 5 mundos |
|---|---:|---:|---:|---:|---:|
| ***Straddle* + asas 35k/68k (plano)** | 0,65 a 1,01 | 0,41 a 0,71 | 0,70 / 0,71 | 0,65 / 0,41 | −9,5 a −27,5 |
| *Straddle* sem asas | 1,27 a 1,39 | 0,63 a 1,18 | 1,27 / 1,18 | 1,31 / 0,77 | −10,5 a −34,1 |
| *Straddle* + só a asa de call | 0,93 a 1,35 | 0,56 a 1,07 | 1,07 / 1,07 | 0,93 / 0,56 | −9,6 a −28,3 |
| ***Strangle* 44k/60k sem asas** | 0,82 a 1,04 | 0,55 a 1,49 | 0,89 / 1,49 | 0,91 / 0,88 | −6,6 a −23,8 |
| *Strangle* + asa de call 70k | 0,59 a 0,96 | 0,61 a 1,36 | 0,72 / 1,36 | 0,59 / 0,61 | −5,6 a −17,7 |
| *Iron condor* 35/44–60/70 | 0,32 a 0,55 | 0,36 a 0,72 | 0,35 / 0,72 | 0,32 / 0,36 | −5,3 a −16,1 |
| Trava de put 44/35 | 0,02 a 0,58 | 0,03 a 1,49 | 0,27 / 0,91 | 0,02 / 0,03 | −3,1 a −10,7 |
| Trava de call 60/70 | −0,05 a 0,28 | −0,07 a 0,70 | 0,07 / 0,23 | 0,28 / 0,70 | −3,4 a −11,3 |
| *Straddle* + asas 40k/62k (rodada anterior, 4 mundos) | 0,07 a 0,55 | 0,17 a 0,37 | — | — | −2,8 a −21,7 |

**Leitura, estrutura por estrutura:**

- **Plano atual:** o pior Sharpe entre as estruturas que vendem volatilidade a sério, nos cinco mundos. As asas custam 0,81% e devolvem de 20% a 50% disso, conforme o mundo.
- ***Strangle* 44k/60k:** rende de 0,82% a 1,04% com 55% a 70% da oscilação do *straddle*. Recebe a inclinação da put e gira metade do hedge (0,14% a 0,16% ao mês, contra 0,28% a 0,31%).
- ***Straddle* a 0,5× sem asas:** é a linha "sem asas" dividida por dois. Dá cerca de 0,65% ao mês com metade da oscilação, parecido com o plano e com cauda comum menor.
- **Trava de call ("vender a loteria de alta"):** perto de zero. De memória, de outubro de 2019 a dezembro de 2025 o BTC teve uns 10 meses acima de +30% e 2 abaixo de −30%. O mercado cobra pouco pela alta (62%) justamente onde ela mais acontece.
- **Trava de put:** é aposta de direção disfarçada. Rende 0,58% se os saltos forem para cima e zero se forem para baixo.
- **Asas mais perto (±20%):** morrem. Custam quase tudo o que o *straddle* rende.

### Março de 2020 e maio de 2021

Não tenho os preços daqueles dias; o teste de 87 parcelas é que vai medi-los. O que dá para fazer é o análogo: um salto num único passo, no 12º dia, com a posição já em hedge.

| Estrutura | Salto de −40%, vol a 150% (análogo a 12–13/03/2020) | Salto de −25%, vol a 100% (análogo a 19/05/2021) | Salto de +30%, vol a 90% |
|---|---:|---:|---:|
| ***Straddle* + asas (plano)** | **−16,7%** | −13,0% | −14,6% |
| *Straddle* sem asas | −30,0% | −16,4% | −22,8% |
| *Straddle* + só asa de call | −29,4% | −16,1% | −14,8% |
| ***Strangle* 44k/60k** | −25,7% | **−12,1%** | −16,3% |
| *Iron condor* | −12,6% | −8,8% | −9,3% |

- **As asas de ±30% só ganham no salto único e enorme.** Num −40% de uma vez, poupam 13 pontos contra o *straddle* nu e 9 contra o *strangle*.
- **Num −25%, quase não ajudam.** O salto cai dentro das asas. Foi por isso que o pior 1% da simulação mal mudou com elas.
- **Para igualar o plano no salto de −40%,** o *strangle* teria de rodar a 0,65× e o *straddle* nu a 0,55×. Aí o *strangle* rende de 0,53% a 0,68%, com cauda comum de −4% a −15%.

**Veredito frio:** por unidade de risco comum, o *strangle* é melhor. Por unidade de risco de salto único, o plano com asas é melhor. Nenhum dos dois passa de Sharpe 1,5, e nos mundos com saltos tudo fica entre 0,4 e 1,2.

### O que eu faria com isso

1. **Registrar o *strangle* como segundo braço antes da coleta, e não depois.** O plano diz que um INCONCLUSIVO encerra "sem testar variantes", e está certo: qualquer variante escolhida depois de ver as 87 parcelas fica contaminada. Os arquivos do Tardis já trazem todos os preços de exercício, então o braço não custa consulta nova.
2. **Regra sugerida para o braço:** vender a put e a call mais perto de 1 desvio (`futuro × exp(±vol no dinheiro × √prazo)`), sem asas, a 1×, com a mesma tabela de veredito. Relatar também a 0,65×. Nenhum terceiro braço.
3. **Vault necessário, se o modelo valer:** a 0,82%–1,04% ao mês, US$ 20 mil ao fundador pedem de US$ 10,7 a 13,5 milhões, contra uns US$ 19,5 milhões a 0,57%.

**O que esta conta não sabe:** a inclinação de um dia agitado pode não ser a de sempre. Se a put de 44.000 costuma pagar menos, a vantagem do *strangle* encolhe.

## Parte 2 — Portfólio de motores

### 2.1 A aritmética

**Sharpe combinado** de `N` motores iguais, com Sharpe `S` e correlação `ρ`: `S × √(N / (1 + (N − 1)ρ))`.

| Motores, cada um com Sharpe 1,15 | ρ = 0 | ρ = 0,3 | ρ = 0,6 |
|---|---:|---:|---:|
| 3 | 1,99 | 1,57 | 1,34 |
| 4 | 2,30 | 1,67 | 1,37 |

- **A correlação que importa é a da crise.** Vender volatilidade, formar mercado e ser contraparte perdem juntos num dia de cascata. Eu usaria a coluna de 0,3 a 0,6, e não a de zero.
- **O ganho real fica entre 1,3 e 1,7,** e não em 2 ou mais.

**Margem entre praças.** Derive, Hyperliquid e Polygon não compensam margem entre si.

- **Cada praça é um silo,** dimensionado para o seu próprio pior caso. Três silos independentes prendem 3 vezes a reserva de um; com margem única bastaria √3. São 73% a mais de capital parado.
- **O depositante não recebe a diversificação.** Quem deposita no vault da Derive leva só o motor da Derive. Juntar os motores para ele exigiria um contrato nosso movendo dinheiro por pontes entre três redes, que é o tipo de risco operacional que um fundador solo não deve assumir.
- **Quem diversifica é a renda do fundador,** somando taxas de produtos separados.

**Quanto fica com o fundador** (conferido hoje na documentação):

| Onde o motor roda | Parte do lucro para o fundador | Observação |
|---|---:|---|
| Vault da Derive | 18% | 20% menos os 10% retidos pela Derive |
| Vault nativo da Hyperliquid | 10% | fixo; o líder mantém 5% do vault; criar custa 10 mil USDC |
| Banca própria | 100% | sem captação |

- **Um vault nativo da Hyperliquid não pode negociar HIP-3 nem spot.** A D-050, se passar, só roda em banca própria ou num contrato nosso.
- **US$ 1 de lucro em banca própria vale o mesmo, para o fundador, que US$ 5,6 de lucro no vault da Derive** ou US$ 10 num vault da Hyperliquid.

**Capital para US$ 20 mil por mês ao fundador:**

| Arranjo | Lucro de motor necessário | Capital |
|---|---:|---|
| Só o vault da Derive, a 0,57% ao mês | US$ 111 mil | ~US$ 19,5 milhões de terceiros |
| Só o vault da Derive, a 0,9% (*strangle*, modelo) | US$ 111 mil | ~US$ 12,3 milhões de terceiros |
| Vault da Derive de US$ 5 milhões a 0,9% + motores leves em banca própria | US$ 45 mil + US$ 11,9 mil | US$ 5 milhões de terceiros + a banca que os motores leves pedirem |
| Só motores leves em banca própria | US$ 20 mil | a banca que eles pedirem |

**A régua que eu trocaria:** em vez de "3 a 5 vaults de US$ 20–40 mil de lucro cada", um vault pesado em capital (opções) para o dinheiro de terceiros e os motores de microestrutura em banca própria. Os motores leves têm teto baixo de capacidade e não precisam de depositante.

### 2.2 Motores novos: o que ainda enxergo

**Descorrelacionado, limpo e na régua de US$ 20–40 mil: nenhum.** Repassei as famílias fora do cemitério e todas caem num destes casos:

- **Dispersão de volatilidade (vender BTC, comprar ETH):** o estudo dá 5,5 pontos de ganho em BTC e 1,0 em ETH para quem vende. Quem compra ETH paga esse 1,0 mais duas vezes o custo. Sobra perto de 1 ponto, uns 0,24% ao mês.
- **Opções perpétuas e a mesma venda em outra praça (Paradex):** é o mesmo prêmio de volatilidade. Aumenta a capacidade do motor 1 e não diversifica.
- **Crédito, seguro de contratos e liquidações em mercados finos:** famílias já fechadas (crédito, D-034, pós-cascata, xyz × io) ou que pedem julgamento manual.

**O que sobra é um complemento, e não um motor novo:**

#### Balcão de cotações privadas na Derive

- **Mecanismo:** 73% do prêmio de BTC na Derive passa por cotação privada (RFQ). A documentação não descreve aprovação para responder: qualquer conta com a permissão de RFQ pode cotar, e pacotes de várias pernas fecham de uma vez.
- **Pagador:** quem pede cotação para vender ou comprar opções fora do livro e aceita o preço do respondedor.
- **Por que capital:** a opção comprada fica na conta até o vencimento, com margem.
- **Por que encaixa:** roda na mesma conta do motor de volatilidade. É o único lugar em que a margem se soma. Se os pedidos forem de venda, compramos as asas ao preço de compra, em vez de pagar 82% no livro. Se forem de compra, vendemos volatilidade acima do livro.
- **Equação:** `prêmio mensal por RFQ × margem do respondedor × nossa fatia`. Prêmio: ~US$ 17,5 milhões (73% da mediana de US$ 24 milhões, da porta). Margem de 2% a 4% do prêmio é suposição minha. Com 5% a 10% de fatia, de **US$ 17 a 70 mil por mês**.
- **Risco:** maldição do vencedor contra 3 ou 4 formadores profissionais com hedge na Deribit. E é correlacionado com o motor 1: melhora o Sharpe dele, sem criar renda independente.
- **Cauda:** comprado em opções, a perda é o prêmio pago. Vendido, é a mesma cauda do motor 1.

**Teste mata-rápido, offline, 1 a 2 horas:**

- **Fonte:** as 90 páginas de histórico de negócios da Derive já em disco, da D-058. Trazem preço, preço de referência, direção, identificador de RFQ, papel e carteira. **Zero consultas.** Ler esses brutos para outro fim exige aval do fundador.
- **Medida:** nos negócios por RFQ, margem do respondedor = diferença entre o preço e a referência do mesmo instante, em % do prêmio e em US$ por mês. Fatia das 5 maiores carteiras. Divisão dos pedidos entre venda e compra, por distância do dinheiro.
- **Hipótese nula:** fora das 5 maiores, a margem é zero ou negativa.
- **Controle:** a mesma medida nos negócios do livro aberto, onde a margem deve ser cerca de meio spread. Se der igual à do RFQ, o balcão não paga nada a mais.
- **Limite:** o histórico não mostra o preço depois do negócio. O teste só mata; não confirma.

| Veredito | Critério |
|---|---|
| **SEGUE (para observar pedidos ao vivo, sem cotar)** | margem bruta dos respondedores ≥ US$ 300 mil por mês na mediana dos 6 meses, ≥ 2% do prêmio, e carteiras fora das 5 maiores com 10% ou mais |
| **PARAR** | margem abaixo de US$ 150 mil por mês, ou 5 maiores com 95% ou mais, ou controle igual ao RFQ |
| **INCONCLUSIVO** | o resto |

### 2.3 Com brutal honestidade

- **Não sobrou motor novo fora da pista.** O que há são a Derive (com uma estrutura melhor a registrar e o balcão como melhoria), a D-050, `v5b`/`v6` e a forma rebaixada do Motor 2.
- **Desses, só dois são independentes de verdade:** venda de volatilidade e microestrutura. Um portfólio de dois motores com correlação de crise de 0,3 a 0,6 leva um Sharpe de 1,15 a cerca de 1,3–1,4.
- **O gargalo continua sendo a captação,** e não o número de motores: mesmo no melhor caso do modelo, a Derive pede mais de 10 vezes tudo o que os vaults de lá somam hoje.
- **A saída que a aritmética aponta** é pôr os motores leves em banca própria, onde o fundador fica com tudo, e não dividir o lucro deles com depositantes.

## Governança

- O segundo braço e o teste do balcão são propostas. Exigem plano e aval do fundador antes de qualquer conta de retorno.
- O plano de cinco anos, a D-058 e a D-050 não foram tocados. As fotos da Derive foram só lidas.
- A simulação ficou fora do repositório.

## Fontes externas

- [Regras para líderes de vault na Hyperliquid](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/for-vault-leaders)
- [Cotações privadas (RFQ) na Derive](https://docs.derive.xyz/trading/rfq.md)
- [Taxas de negociação da Derive](https://docs.derive.xyz/integrators/trading/trading-fees.md)
- [Estudo público do prêmio de variância](https://github.com/LeonB1501/crypto-variance-risk-premium)
