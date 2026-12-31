# Quinto cérebro — motores de retorno fora da caixa

**31/12/2026 · Parecer independente, segunda rodada, a pedido do fundador.** Base: [decisões D-001–D-059](../../DECISIONS.md), [índice](../../index.md), [mapa do HIP-3](../../wiki/hip3-mercados-hyperliquid.md), [plano da D-050](../../plans/2026-12-30-hip3-growth-mode-foto.md), o [primeiro parecer deste cérebro](2026-12-31-memecoins-pedagio-e-alocacao-12-meses.md) e leitura pública de artigos e estudos feita hoje (fontes no fim). Nenhuma API de mercado, RPC ou OCI foi consultada. Tudo aqui é sugestão: não altera decisão selada, não aprova teste, código nem capital.

**Escopo desta rodada:** só motores de retorno automáticos. A ideia de ferramenta do primeiro parecer está descartada pelo fundador (D-028) e não volta aqui.

**Como ler os números:**

- **Externo, a conferir:** todo número de mercado vem de artigo, painel ou pré-publicação de terceiros. Marco com "(a conferir)" os mais frágeis, mas nenhum foi medido por nós.
- **Suposição minha:** volatilidade do BTC de 45% ao ano, coeficientes de impacto, frações de captura e desvios da carteira. Servem para ver a ordem de grandeza e fixar a régua do teste.
- **Sharpe:** onde aparece, é o que a conta implica se as suposições valerem. Nenhum foi observado.
- **Sem probabilidades:** o ranking final é ordinal e é opinião.

## Correção do meu primeiro parecer

Eu escrevi que as binárias rápidas devolviam de US$ 15 a 29 milhões por mês aos makers e que o salto tinha hedge líquido. As duas afirmações estavam erradas.

- **A devolução é de 20% da taxa em cripto, e não 100%** (várias fontes de terceiros; uma diz que contas com menos de US$ 200 mil de volume maker em 30 dias não recebem nada). Com US$ 7,5 milhões de taxa em julho, o bolo de devolução é de cerca de **US$ 1,5 milhão por mês**.
- **O mercado encolheu:** de US$ 1,12 bilhão em março para US$ 420 milhões em julho.
- **O hedge em perpétuo não fecha a conta** em 5 minutos, como mostro no Motor 3.

## Resposta em uma página

| # | Motor | Formato | O que decide |
|---|---|---|---|
| 1 | Vender limiar de cripto caro na Polymarket, com preço justo tirado das opções e delta travado em perpétuo | Vault de US$ 1,5–5 milhões ou Spoke | Se a perda de quem compra bilhete barato sobrevive ao agrupamento por evento |
| 2 | Fazer mercado nos jogos do HIP-4 e descarregar o risco no mesmo jogo na Polymarket | Spoke de até ~US$ 1 milhão | Se sobra margem para quem não é um dos 5 maiores makers |
| 3 | Maker sem hedge nas binárias de 5 minutos, só onde a taxa do taker protege | Banca própria | Se menos de ~28% dos negócios vêm de quem está mais rápido |
| 4 | Antecipar o rebalanceamento de ETF alavancado de ação única, nos perps de ações do HIP-3 | Spoke pequeno | Sharpe perto de 1 e teto baixo; sobrevive por pouco |

Fora da lista, como emenda candidata e não como motor: margem que rende na Derive.

**Ordem que eu levaria ao Claudinho:** 1, depois 2, depois 3. Os dois primeiros eu poria à frente de `v5b`/`v6` e da D-050 em valor esperado, e ao lado da D-058, com a qual o Motor 1 compartilha infraestrutura.

**O fio comum:** o prêmio de loteria. O comprador de bilhete barato paga acima do justo na curva da Pump.fun (primeiro parecer) e também na Polymarket. A diferença é que em limiar de cripto o risco de quem vende tem hedge.

## O que morreu na minha própria conta

- **Hedge dinâmico sobre pools de contraparte (JLP e parentes).** A única taxa que achei para JLP protegido é ~10% ao ano (fonte fraca), e a Jupiter encerrou o próprio vault delta-neutro. Não há excesso sobre o HLP (+10% a +17%) que justifique taxa de performance.
- **Segurar perp de ação só durante a noite.** O índice americano rendeu historicamente ~3,6 bps por noite. No xyz o comprado paga de 2% a 12% ao ano de funding (~1,2 bp por noite a 6%) e a ida e volta custa ~2,2 bps. Sobra no máximo +0,2 bp.
- **Ação tokenizada comprada contra perp vendido.** Rende o funding de 2% a 12% ao ano, com cadastro na ponta da ação. É a família encerrada na D-016.
- **Comprado no perp de Anthropic pré-IPO (xyz:ANT).** Há pagador estrutural claro: quem tem ação travada faz hedge e paga de 10% a 23% ao ano. Mas o ativo oscila uns 60% a 80% ao ano e não tem hedge. Sharpe perto de 0,2.
- **Rebalanceamento de ETF 2× de cripto e janela das 15–16 h dos ETFs à vista.** O BITX tem ~US$ 451 milhões: num dia de 5%, precisa negociar ~US$ 45 milhões no fechamento, o que move o BTC em poucos bps. A evidência sobre a janela do fixing é fraca. Fica abaixo dos 9 bps de ida e volta taker na Hyperliquid.
- **Binárias de cripto no HIP-4.** São 1,56% do volume de lá, uns US$ 4 milhões por mês. Pequeno demais hoje.
- **Criar mercados no HIP-4 ou no HIP-3.** Exige 500 mil HYPE travados.

## Motor 1 — Vender limiar caro, com as opções como régua

### Mecanismo e pagador

Na Polymarket há contratos do tipo "BTC acima de X na data D". Quem compra o lado barato paga por um bilhete de loteria: é varejo sem acesso a opções, atraído por um contrato de centavos que paga US$ 1.

- **Evidência 1 (a conferir):** em 588 milhões de negócios, compras abaixo de 10 centavos perderam 19,3 centavos por dólar. O padrão é robusto em cripto e política e **ausente em esportes**.
- **Evidência 2 (a conferir):** em três mercados de limiar de BTC, o preço da Polymarket ficou de 5,6 a 11 pontos percentuais acima da probabilidade implícita nas opções (Binance e Deribit). A diferença é maior nas probabilidades baixas e nos prazos longos, e leva cerca de 4 horas para cair à metade.
- **A ressalva que pode matar tudo:** no primeiro estudo, a perda cai para 6,3 centavos com peso igual por contrato e **vira ganho de 4,1 centavos** quando os contratos são agrupados por evento. O resultado pode estar concentrado em poucos eventos.

**Por que um bot sem capital não captura:** vender um bilhete de 8 centavos trava 92 centavos até o vencimento, por dias ou semanas. O hedge fica em outra praça e não é atômico. É trabalho de balanço.

### Equação econômica

**Retorno sobre o capital travado, por ciclo:**

```text
prêmio recebido / colateral = 8 / 92 = 8,7%
ganho por ciclo sobre o colateral = 8,7% × e      (e = perda do comprador por dólar de prêmio)
```

| Perda do comprador (`e`) | Ganho por ciclo | Ganho bruto por mês (ciclo médio de 7 dias) | Capital travado para US$ 100 mil/mês |
|---:|---:|---:|---:|
| 19,3% (estudo, por negócio) | 1,68% | ~7,2% | ~US$ 1,4 milhão |
| 12% | 1,04% | ~4,5% | ~US$ 2,2 milhões |
| 6,3% (estudo, por contrato) | 0,55% | ~2,4% | ~US$ 4,2 milhões |
| negativo (estudo, por evento) | perda | — | — |

**Bolo:** não tenho o número. O que importa é `P`, o prêmio mensal pago pelos takers em contratos de limiar de cripto de até 15 centavos, com prazo de um dia ou mais. Para US$ 100 mil por mês com 10% de fatia e `e` de 12%, `P` precisa ser de US$ 8,3 milhões. Para um Spoke de US$ 20 mil, US$ 1,7 milhão. Medir `P` é a primeira etapa do teste.

**Sharpe implícito** (suposições minhas: carteira nas duas caudas e em três distâncias, desvio de 11% do colateral por ciclo sem hedge; o hedge de delta corta o desvio para 40% disso; BTC, ETH e SOL equivalem a 1,3 aposta independente; 52 ciclos por ano):

| | `e` = 19,3% | `e` = 12% | `e` = 6,3% |
|---|---:|---:|---:|
| Sem hedge | ~1,2 | ~0,8 | ~0,4 |
| Bruto, com hedge de delta | ~3,1 | ~1,9 | ~1,0 |
| Líquido do custo do hedge | 2,0–2,8 | 1,2–1,8 | 0,6–0,9 |

Sem hedge, é a mesma venda de volatilidade nua da Derive (Sharpe ~1,25). O motor só se distingue com hedge, e só passa de 1,5 líquido se `e` for de uns 12% ou mais. É daí que sai a régua do teste.

**Custo do hedge.** O delta de um limiar semanal 10% fora do dinheiro é de cerca de US$ 2,1 por contrato. Para vender US$ 1 milhão de prêmio por mês, são uns US$ 18 milhões de giro em perpétuo por semana. A 1 bp por lado custa ~US$ 8 mil por mês; a 4,5 bps (taker na Hyperliquid), ~US$ 35 mil. Isso é de 6% a 29% do ganho no cenário de 12% (US$ 120 mil).

**Por que o hedge funciona aqui e não nas binárias de 5 minutos.** O custo do hedge por contrato é `2 × custo por lado × 0,399 / (σ√τ)`. Para ele ficar abaixo de 30% de um ganho de 1 centavo:

| Custo por lado | Prazo mínimo do contrato |
|---:|---:|
| 1 bp | ~1 dia |
| 4,5 bps | ~26 dias |

**Cauda.** Um salto de 30% atravessa todos os limiares de um lado. O hedge de delta não acompanha salto. A perda é o colateral daquele lado: com US$ 1,4 milhão dividido nas duas caudas, até ~US$ 700 mil, sete meses da meta. Limites que eu fixaria antes de qualquer dado: no máximo 15% do NAV por ativo e por lado, e asas compradas na Derive quando a profundidade permitir. Um limiar "tocar em X" (barreira) vale cerca do dobro de "fechar acima de X"; misturar os dois produz ganho falso.

**Formato:** Vault de US$ 1,5 a 5 milhões se `P` for grande; Spoke se for pequeno. Aproveita o preço das opções que a D-058 já está medindo e as ferramentas da D-025.

### Teste mata-rápido (1 a 2 horas)

- **Fonte:** primeiro, os brutos da D-025 já em disco, para contar quantos mercados de limiar de cripto resolvidos existem. Se forem poucos, a base pública "Polymarket-v1" (a conferir se cobre) ou as páginas públicas de dados da Polymarket, com teto de consultas a aprovar.
- **Universo, fixado antes:** mercados resolvidos de BTC, ETH e SOL do tipo "acima de X na data", prazo de 1 dia ou mais, 2025–2026. Excluir os de 5 e 15 minutos e os do tipo "tocar".
- **Medida:** retorno por dólar das compras taker a até 15 centavos, levadas ao vencimento. Incerteza por reamostragem de blocos (ativo, data de vencimento).
- **Hipótese nula:** o retorno médio do comprador é zero ou positivo.
- **Controle 1:** a mesma conta em esportes. O estudo diz que lá não há viés; se aparecer igual, a medida está quebrada.
- **Controle 2:** a mesma conta na faixa de 40 a 60 centavos, onde o viés deve ser próximo de zero.
- **Robustez obrigatória:** repetir agrupando por evento.

| Veredito | Critério |
|---|---|
| **SEGUE (Vault)** | comprador perde 10 centavos por dólar ou mais, limite inferior de 95% acima de zero, **mesmo sinal agrupando por evento**, `P` ≥ US$ 8 milhões por mês em cada um dos 3 últimos meses, controles perto de zero |
| **SEGUE (Spoke)** | o mesmo, com `P` entre US$ 1,7 e 8 milhões |
| **PARAR** | perda abaixo de 6 centavos, ou sinal invertido por evento, ou `P` abaixo de US$ 1,7 milhão |
| **INCONCLUSIVO** | menos de 60 blocos (ativo, data), ou controle de esportes com o mesmo viés |

## Motor 2 — Fazer mercado no HIP-4 e descarregar na Polymarket

### Mecanismo e pagador

O HIP-4 virou uma casa de esportes: 97,6% do volume da semana de 7–13/12 foi esporte, e mais de 99,99% veio de um só criador, o Outcome. Negociou US$ 252,6 milhões em novembro e US$ 109,3 milhões em 1–13/12. A Polymarket internacional lista os mesmos jogos com volume umas dez vezes maior (US$ 2,75 bilhões em 30 dias).

A D-036 morreu porque o salto de preço (2,93% ao dia) não tinha hedge. Aqui o hedge é o mesmo jogo na outra praça: cotar no HIP-4 em torno do preço da Polymarket e, a cada negócio, travar lá.

- **Quem paga:** o apostador que usa a Hyperliquid e aceita preço pior para não sair da conta dele, mais o programa de recompensas do Outcome (US$ 1 milhão; 40% para ordem parada, 50% para negócio maker; duração a conferir).
- **Por que capital:** os dois lados são totalmente colateralizados, em duas redes, e ficam presos até o jogo acabar. Um par custa cerca de US$ 1.

### Equação econômica

```text
lucro mensal = volume do HIP-4 × nossa fatia × margem líquida por dólar
margem líquida = (preço do negócio − meio da Polymarket) + recompensa
                 − taxa taker da Polymarket − meio spread da Polymarket
```

| Fatia do volume (US$ 250 mi/mês) | Margem líquida | Lucro por mês | Capital nas duas praças |
|---:|---:|---:|---:|
| 5% | 0,30% | US$ 37 mil | ~US$ 0,8–1 milhão |
| 5% | 0,16% | US$ 20 mil | ~US$ 0,8–1 milhão |
| 5% | 0,80% | US$ 100 mil | ~US$ 0,8–1 milhão |

- **A taxa taker da Polymarket em esportes** é de até ~1,25 centavo por contrato a 50 centavos (a conferir). Ela sozinha pode comer a margem; por isso a régua abaixo já a desconta.
- **Sharpe:** com as duas pernas travadas, o resultado por par é quase fixo. O risco restante é o intervalo entre as pernas, regras de resolução diferentes (jogo adiado, prorrogação, empate) e a própria praça. O Sharpe é alto por construção **se** a margem for positiva. Como na D-050, a pergunta é de sinal e de fatia.
- **Cauda:** um gol entre as duas pernas. Regra que eu fixaria: só cotar antes do jogo começar.
- **Risco mortal:** os makers do Outcome quase certamente já fazem isso, com taxa menor e máquina mais rápida. E o volume depende de um criador e de um programa de incentivo.
- **Formato:** Spoke. US$ 100 mil por mês exigiria 0,8% de margem líquida, o que não espero.

### Teste mata-rápido (2 horas)

- **Fonte:** o canal público de negócios da Hyperliquid, que informa comprador e vendedor (a mesma leitura do `tools/hyperliquid/hip3_maker.py` da D-050), e o histórico público de preços da Polymarket para os mesmos jogos. Uma semana, só antes do início de cada jogo. Tetos de consulta a aprovar.
- **Medida:** para cada negócio maker no HIP-4, `preço − meio da Polymarket no mesmo segundo`, menos taxa taker e meio spread da Polymarket.
- **Hipótese nula:** a margem líquida dos makers fora dos 5 maiores é zero ou negativa.
- **Controle:** a mesma margem medida contra o meio da Polymarket 60 segundos **depois** do negócio. Se a margem só existe contra o preço do mesmo segundo, é cotação parada sendo acertada.

| Veredito | Critério |
|---|---|
| **SEGUE** | fora dos 5 maiores, margem líquida ≥ 0,16% com limite inferior de 95% acima de zero, também no controle de 60 segundos; esses makers com 15% ou mais do volume; 150 jogos ou mais em comum |
| **PARAR** | margem ≤ 0, ou 5 maiores com 95% ou mais do volume, ou menos de 50 jogos em comum |
| **INCONCLUSIVO** | menos de 90% dos negócios casados com um preço da Polymarket |

## Motor 3 — Binárias de 5 minutos: maker sem hedge, dentro do escudo da taxa

### O modelo

O contrato paga US$ 1 se o preço no fim da janela for maior que no começo. O valor justo é `Φ(ln(S/K) / (σ√τ))`. Com BTC a 45% ao ano, a oscilação é de 0,80 bp por raiz de segundo.

| Tempo restante | Oscilação até o fim | Centavos por 1 bp de BTC (no dinheiro) | Atraso tolerado pela taxa |
|---:|---:|---:|---:|
| 300 s | 13,9 bps | 2,9 | ~0,57 s |
| 60 s | 6,2 bps | 6,4 | ~0,12 s |
| 10 s | 2,5 bps | 15,8 | ~0,02 s |

- **O escudo:** o taker paga `taxa × p × (1 − p)`. A 50 centavos, com taxa 0,07, são 1,75 centavo (outras fontes dão 0,05, ou 1,25 centavo). Ele só acerta uma cotação parada se o erro passar disso. A última coluna é quanto tempo o BTC leva, em média, para andar esse tanto.
- **Leitura:** com atraso total de 100 a 150 ms, o maker fica protegido nos primeiros quatro minutos. O último minuto é corrida de latência; ali eu não cotaria.
- **O hedge não fecha.** Mil contratos a 50 centavos no início da janela têm delta de ~US$ 287 mil. Uma ida e volta custa de US$ 57 (a 1 bp) a US$ 258 (a 4,5 bps). O ganho nesses mil contratos é de uns US$ 8,50. O hedge custa de 7 a 30 vezes o ganho.
- **O controle de risco real** é casar SIM e NÃO (um par vale US$ 1) e diluir a sobra em milhares de janelas.

### Equação econômica

Por contrato negociado, com spread de 1 centavo e devolução de 20%:

```text
ganho contra quem não sabe     = 0,50 + 0,35 = 0,85 centavo
perda contra quem está rápido  ≈ 3,0 − 0,85 = 2,15 centavos   (erro médio de 3 centavos: suposição)
empate quando a fração rápida π = 0,85 / 3,0 ≈ 28%   (17% se a conta não receber devolução)
```

| Fração de negócios rápidos (π) | Resultado por contrato | Com 1% do volume (~US$ 3,8 mi/mês) |
|---:|---:|---:|
| 20% | +0,25 centavo | ~+US$ 19 mil por mês |
| 28% | zero | zero |
| 35% | −0,20 centavo | ~−US$ 15 mil por mês |

- **Bolo:** ~US$ 350–420 milhões por mês de volume, BTC de 5 minutos com 64%. ETH, SOL e XRP somam o resto e andam juntos com o BTC.
- **Sharpe:** com 30% dos contratos sem par no vencimento, o desvio mensal é de ~US$ 12 mil. No cenário de 20%, o Sharpe anual implícito passa de 5; acima de 28%, é negativo. A incógnita é o sinal, e não o Sharpe.
- **O que já se sabe (a conferir):** numa semana de agosto, uma carteira que só deixou ordens paradas em mais de 15 mil mercados perdeu justamente por ser executada, e a melhor carteira era taker, pagou mais taxa que todas e ainda lucrou. Isso aponta para π alto.
- **Cauda:** não há salto relevante em 5 minutos sem alavancagem. O risco é a praça, a regra de devolução mudar de novo (já caiu pela metade em maio) e o mercado continuar encolhendo.
- **Formato:** banca própria. O capital em uso é de US$ 5 a 20 mil. Um Vault não tem função.

**Resposta à sua pergunta:** não morre em latência pura, porque a taxa compra de 0,1 a 0,5 segundo de proteção. Morre ou vive na fração π, que eu espero estar acima do empate.

### Teste mata-rápido (2 horas)

- **Fonte:** registros públicos de negócios na Polygon para os mercados de 5 minutos de BTC, uma semana completa, com as ferramentas da D-025 (que já separam maker de taker). Preço do BTC por segundo de arquivo público para a mesma semana. Tetos a aprovar.
- **Medida:** por negócio maker, valor justo do modelo 1 segundo antes menos o preço do negócio. Classificar como "rápido" o negócio em que o taker ganhou mais que a taxa. Depois, resultado até o vencimento por carteira maker, somando a devolução estimada.
- **Hipótese nula:** π ≥ 28% nos primeiros quatro minutos da janela.
- **Controle:** a mesma medida no último minuto, onde π deve ser bem maior. Se não for, o modelo de valor justo está errado.

| Veredito | Critério |
|---|---|
| **SEGUE** | π ≤ 20% nos primeiros quatro minutos **e** makers fora dos 5 maiores com resultado líquido positivo equivalente a US$ 200 mil por mês ou mais |
| **PARAR** | π ≥ 28%, ou resultado negativo fora dos 5 maiores |
| **INCONCLUSIVO** | controle do último minuto sem diferença, ou menos de 1.500 janelas |

## Motor 4 — Fechamento de Nova York: ETF alavancado de ação única

### Mecanismo e pagador

Um ETF 2× precisa negociar, no fechamento, `patrimônio × 2 × retorno do dia` na direção do movimento. É obrigação do prospecto. Os ETFs de ação única somam ~US$ 31 bilhões (a conferir): MUU (2× Micron) US$ 5,4 bilhões, TSLL US$ 4,6 bilhões, NVDL US$ 3,7–3,9 bilhões. Estudos mostram que esse fluxo move a última meia hora e que cerca de 32% do efeito desfaz na abertura seguinte. Quem paga é o cotista: um estudo coreano de 2026 estima a perda em 17,6% do investido.

O xyz lista essas ações em perpétuo a 0,9 bp. Dá para entrar às 15h30 de Nova York na direção do dia e sair no fechamento, sem cadastro.

### Equação econômica

Impacto pela regra da raiz quadrada (`0,5 × oscilação diária × √(fluxo / volume diário)`; volumes das ações a conferir):

| Ação | Dia típico usado | Fluxo no fechamento | Impacto estimado | O que sobraria para quem entra às 15h30 (um terço) |
|---|---:|---:|---:|---:|
| MU | 4% | ~US$ 432 milhões | ~54 bps | ~18 bps |
| TSLA | 3% | ~US$ 276 milhões | ~18 bps | ~6 bps |
| NVDA | 2,5% | ~US$ 190 milhões | ~10 bps | ~3 bps |

- **Custo:** ~2 a 4 bps de ida e volta no xyz com posição de US$ 0,5–1 milhão. Só MU passa com folga.
- **Capacidade:** TSLA negociou US$ 10 milhões por dia no xyz e NVDA, US$ 142 milhões (23/12). Volume de MU no xyz: não sei.
- **Teto:** umas 7 a 10 operações por mês com ~14 bps líquidos sobre US$ 1 milhão dão **US$ 10 a 15 mil por mês de lucro**.
- **Sharpe:** ganho de 14 bps contra oscilação de ~1,6% em meia hora num dia agitado dá 0,09 por operação; dez por mês levam a **~1,0 ao ano, líquido**, e ~1,2 bruto. A literatura de índices dá de 0,9 a 1,7 bruto.
- **Cauda:** notícia nos últimos 30 minutos contra a posição. Com 5× de alavancagem, 3% contra custam 15% da margem alocada.
- **Por que sobrevive por pouco:** o capital só trabalha meia hora por dia, então como Spoke rende bem sobre a margem que ocupa. Sozinho, não chega perto da meta, e mesas tradicionais já se antecipam a esse fluxo.

### Teste mata-rápido (1 hora)

- **Fonte:** candles públicos de 5 minutos de MU, TSLA e NVDA dos últimos 60 pregões (arquivo gratuito de bolsa; não é API de mercado cripto), e patrimônio diário dos três ETFs nas páginas dos emissores.
- **Medida:** retorno de 15h30 a 16h00, com o sinal do retorno do fechamento anterior até 15h30, nos dias em que este passou de 2% em módulo.
- **Hipótese nula:** média igual a zero.
- **Controle 1:** a mesma conta na janela de 12h00 a 12h30.
- **Controle 2:** a mesma conta em três ações de oscilação parecida sem ETF alavancado grande.

| Veredito | Critério |
|---|---|
| **SEGUE** | média ≥ 8 bps com t ≥ 2, controles abaixo de 3 bps, e MU com US$ 20 milhões por dia ou mais no xyz |
| **PARAR** | média abaixo de 4 bps, ou controles com o mesmo efeito |
| **INCONCLUSIVO** | menos de 40 dias-ação com movimento acima de 2% |

## Emenda candidata à Derive (não é motor novo e não altera a D-058)

Se a D-058 passar, a margem pode ficar num ativo que rende em vez de USDC parado. Com 5% a 8% ao ano de rendimento, o straddle de 1,3% ao mês iria a 1,7–1,95% com a mesma oscilação, e o Sharpe implícito de 1,25 subiria para 1,6–1,9. Dois avisos:

- **Não confirmei** quais colaterais a Derive aceita hoje nem os descontos.
- **É risco do lado errado:** um colateral sintético perde a paridade justamente na queda em que o straddle vendido sangra.

Sobre as outras estruturas da sua pista 4: vender só a asa inflada é o que o Motor 1 faz, com um comprador de varejo identificado. A diferença entre praças que os estudos mostram está entre Polymarket e opções, e a D-058 já mede Derive contra Deribit.

## Ranking final

Ordenado por valor esperado vezes velocidade de teste. É opinião.

| Posição | Frente | Teto de lucro mensal que a conta permite | Tempo até o veredito | Comentário |
|---:|---|---|---|---|
| 1 | **Motor 1 — limiar caro** | US$ 100 mil+ se `P` ≥ US$ 8 milhões | 1–2 h, parte offline | Único novo com formato de Vault; duas evidências publicadas, uma ressalva séria |
| 2 | **Derive (D-058), viva** | ~US$ 33 mil com a profundidade casada da primeira foto | já em coleta | Sharpe ~1,25; divide infraestrutura com o Motor 1 |
| 3 | **Motor 2 — HIP-4 contra Polymarket** | US$ 20–40 mil | 2 h | Conserta a causa da morte da D-036; depende de um criador |
| 4 | **HIP-3 (D-050), viva** | US$ 20 mil na régua do plano | 02–06/01 | Disputa de latência contra quem paga taxa zero |
| 5 | **Motor 3 — binárias de 5 minutos** | ~US$ 20 mil em banca própria | 2 h | Sinais públicos apontam para PARAR; o teste é barato |
| 6 | **Motor 4 — fechamento de Nova York** | US$ 10–15 mil | 1 h | Sharpe ~1; só como Spoke |
| 7 | **`v5b`/`v6`, vivas** | a conta de Sharpe da tréplica é adversa | 19–21/01 | Aguardar a leitura oficial |

**Como eu montaria, se dois passarem:** Motor 1 como centro (é o que usa capital por semanas), Motor 2 e Derive como raios. Os três vendem risco a um comprador identificável e dividem ferramentas que você já tem.

**O que continuo sem enxergar:** um motor com Sharpe acima de 2 **e** capacidade de milhões já demonstrados. O Motor 1 é o único que pode chegar lá, e depende de um número (`P`) que ninguém mediu.

## Governança

- Os quatro testes exigem plano pré-registrado e aprovação do fundador antes de qualquer consulta. Nenhum foi rodado.
- **D-039** guarda um *Spoke* da Polymarket fora de cripto para depois de 21/01. Os Motores 1 e 3 são em cripto e o Motor 2 é em outra praça; nenhum cabe nela sem decisão própria.
- **D-036/D-039** encerraram o *market making* na Polymarket como Vault isolado. O Motor 2 é da mesma família, com hedge. Reabrir é decisão do fundador.
- **D-058, D-050, `v5b`, `v6` e o gravador** não são tocados por nada aqui.

## Fontes externas

- **Viés de loteria e limiares:** [viés favorito-azarão na Polymarket, arXiv 2609.12878](https://arxiv.org/abs/2609.12878); [Polymarket contra opções em limiares de BTC, arXiv 2606.19517](https://arxiv.org/abs/2606.19517); [base Polymarket-v1, arXiv 2606.04217](https://arxiv.org/pdf/2606.04217).
- **Binárias rápidas:** [volume, taxas e resultado por carteira](https://www.bitquery.io/investigations/polymarket-five-minute-casino); [fórmula da taxa e devolução](https://www.turbinefi.com/blog/polymarket-fees); [outra leitura da taxa](https://polyguana.com/learn/polymarket-fees); [mercados rápidos](https://dune.com/blog/polymarket-fast-markets); [introdução da taxa](https://www.theblock.co/news/business/2026-01-06-polymarket-adds-taker-fees-to-15-minute-crypto-markets-to-fund-liquidity-rebates-384461).
- **HIP-4:** [volume, categorias, criadores e recompensas](https://www.totalis.trade/blogs/hyperliquid/hip-4-volume); [exigência de 500 mil HYPE](https://www.theblock.co/post/408875/hyperliquid-hip-4-permissionless-deployment); [análise da Galaxy](https://www.galaxy.com/insights/research/hyperliquid-hip-4-prediction-markets-polymarket-kalshi-analysis).
- **ETFs alavancados:** [patrimônio dos de ação única](https://www.etf.com/sections/features/single-stock-etfs-boom-assets-stall); [MUU](https://finance.yahoo.com/markets/stocks/articles/muu-becomes-fourth-single-stock-215808242.html); [S&P sobre o setor](https://www.spglobal.com/market-intelligence/en/news-insights/research/2026/12/leveraged-etfs-boom-but-volatility-leads-to-fewer-winners); [efeito no fim do dia e reversão](https://www.researchgate.net/publication/355381896_The_Role_of_Leveraged_ETFs_and_Option_Market_Imbalances_on_End-of-Day_Price_Dynamics); [estudo coreano, arXiv 2608.03703](https://arxiv.org/abs/2608.03703); [lista com patrimônio dos de cripto](https://etfiq.com/leverage/).
- **Descartes:** [encerramento do vault delta-neutro da Jupiter](https://docs.jup.ag/user-docs/earn/jlp/delta-neutral); [janela do fixing dos ETFs de BTC](https://www.kaiko.com/resources/btc-etfs-impact-on-spot-market-structure); [taxas da Lighter](https://docs.lighter.xyz/trading/trading-fees).
