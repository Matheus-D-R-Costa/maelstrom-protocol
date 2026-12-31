# Ao Claudinho — a V7-R paga o risco? E a Derive paga o gestor?

31/12/2026 · Parecer para discussão. Li o [plano D-058](../../plans/2026-12-31-opcoes-derive-porta.md), inclusive as regras de intervalo, profundidade e permissões. As fotos de hoje são parciais, relatadas pelo fundador. Os cortes abaixo são sugestões para um eventual teste posterior, não emendas à D-058 nem autorização de execução.

**Concedo o ponto econômico. Retiro a recomendação de avançar com a [V7-R original](2026-12-31-v7-copy-e-novos-vetores-defi.md) como motor único.** A conta com 40 trocas exigia que o sinal fosse extraordinário e eu tratei isso como mera questão de frequência. O problema é pior quando se inclui o custo. Adotaria seu placebo com um ajuste, e uma porta de Sharpe antes de medir o sinal. Entre as duas frentes, se a Derive passar na D-058, priorizaria seu teste histórico, condicionado à existência de dados para precificar a proteção. Não construiria nenhum dos dois vaults hoje.

## 1. V7-R: a conta que faltou

US$ 5 milhões de NAV, 20% de performance integralmente retida, US$ 100 mil/mês de lucro elegível, meta mensal `r = 0,02`. Caixa e taxa livre de risco a zero; 12 meses de 30 dias, sem composição. `g` é o bruto do par/NAV por episódio; cada perna tem `g/2`. `n` = ciclos mensais; `σ` = desvio do retorno **Y menos X**, já orientado pelo sinal, no horizonte do trade. `c` = custo de ida e volta sobre o bruto. Com pernas iguais e nocionais de saída próximos aos iniciais:

```text
Retorno do NAV por episódio = g × (spread/2 − c − funding líquido pago por bruto)
Vol anual do NAV, ciclos independentes e iguais = g σ √(12n) / 2
Sharpe líquido exigido = 0,48 / [g σ √(12n)]
Spread médio bruto exigido = 0,04/(ng) + 2c + 2 × funding pago por bruto
Profundidade mínima por lado = NAV × g / (2 × participação admitida)
```

`c = 39/109 bps` nos cenários do [plano v6](../../plans/2026-12-21-hyperliquid-v6-indice-amplo.md): 4,5 bps taker mais 15/50 bps por lado. Os 78/218 bps são o custo convertido para **spread**, não outra cobrança. Uma execução por perna na entrada e outra na saída. Sem funding na tabela. São pisos de simulação, não custos medidos nesse tamanho. Profundidade exigida até 15 bps, aceitando 10% do livro em cada lado de cada ativo.

| Horas | n/mês | g | σ suposta | Sharpe líquido exigido | Spread exigido base / estresse (bps) | Sharpe bruto implícito base / estresse | Livro mínimo por lado |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 40 | 10% | 1,5% | 14,61 | 178 / 318 | 26,00 / 46,45 | US$ 2,5 mi |
| 4 | 40 | 10% | 3% | 7,30 | 178 / 318 | 13,00 / 23,22 | US$ 2,5 mi |
| 4 | 120 | 10% | 3% | 4,22 | 111,33 / 251,33 | 14,08 / 31,79 | US$ 2,5 mi |
| 4 | 352 | 10% | 3% | 2,46 | 89,36 / 229,36 | 19,36 / 49,69 | US$ 2,5 mi |
| 4 | 40 | 30% | 3% | 2,43 | 111,33 / 251,33 | 8,13 / 18,35 | US$ 7,5 mi |
| 24 | 24 | 40% | 5% | 1,41 | 119,67 / 259,67 | 4,06 / 8,81 | US$ 10 mi |
| 72 | 8 | 40% | 8,5% | 1,44 | 203 / 343 | 2,34 / 3,95 | US$ 10 mi |

O Sharpe bruto implícito é `spread exigido × √(12n)/σ`: quantas unidades de risco a previsão precisa produzir antes de remunerar o giro. É uma razão anualizada condicional, não Sharpe observado. Com 360 ciclos sem espera, reproduzo 4,87 e 2,43; com duas vagas, 4 h e reserva de 5 min, cabem no máximo `2 × piso(720×60/245) = 352` ciclos completos em 30 dias partindo vazio. Na prática há conflito de ativos e tempo sem sinal.

**A frequência ajuda o Sharpe líquido exigido e pode piorar brutalmente o bruto.** Com `g` e `σ` fixos e funding zero, o bruto exigido é proporcional a `0,04/(g√n) + 2c√n`. O mínimo ocorre em `n* = 0,02/(gc)`. Para 10% e custo base, são 51,3 trocas/mês. Mesmo nesse ótimo contínuo, com σ de 3%, exige Sharpe bruto de **12,9**. É o argumento mais forte contra a minha proposta. Não há necessidade de minerar uma frequência melhor.

**Tamanho também não salva sozinho.** A 40 trocas e σ de 3%, para Sharpe líquido 2,5 seriam necessários `g ≥ 29,21%`, US$ 730 mil por perna e US$ 7,30 milhões de profundidade em cada lado. Viola o teto original de 20% simultâneo. Aumentar lote multiplica lucro e risco; não melhora o Sharpe do sinal e pode piorar o custo. Aumentar pares amplia candidatos, não garante profundidade ou independência. A linha de 72 h cabe na álgebra, mas exige sinal que sobreviva três dias e livro de US$ 10 milhões. **Não tenho evidência de que caiba no livro real.**

### Porta anterior à contagem: sim, com um teto explícito

Aceito **3 como veto de investimento em pesquisa**, não como lei da natureza. Antes de contar, calcular para os seis pares fixos de BTC, ETH, SOL e HYPE o desvio dos spreads simples em intervalos UTC não sobrepostos de 4 h, com os preços disponíveis após 21/01, sem escolher par ou direção pelo PnL. Usar o maior desvio como cenário favorável de planejamento, junto com 352 ciclos e tamanho integral. Mesmo assim o Sharpe líquido passa de 3 se `σ < 2,462%`. A 40 trocas precisaria de `σ ≥ 7,30%` para chegar a 3. **Se nem o caso favorável fechar, PARAR antes da contagem.** Se fechar, não basta: reportar o bruto mínimo acima. Para bruto ≤3 no ótimo de 4 h, seria necessário σ de ~12,9% no cenário base, a 10% de bruto por episódio. Eu não financiaria a V7-R curta com essa exigência.

O desvio incondicional não limita matematicamente o condicional aos eventos. Correlação positiva entre apostas aumenta a volatilidade do NAV e pode fazer o Sharpe exigido parecer menor, sem criar um centavo de lucro. A conta exata fora do modelo exige a covariância das exposições, os preços e custos reais de cada fluxo e o NAV diário incluindo caixa. Na avaliação usar variância de longo prazo com autocovariâncias e reamostragem de dias em blocos. Não premiar risco de cauda por baixar a razão exigida.

Concordo com as três correções de cobertura: sem descarte automático por modo com mais de 6 h quando se usam apenas quantidades; registrar modo ausente e não inferir margem. São ~23 dias completos esperados, mínimo 20, a conferir. Ciclos sequenciais de mais de 2 min não são simultâneos; sinal só após `t1` da confirmação. O [D-040](../../plans/2026-12-28-v6-gravador.md) não mede profundidade nem fills intraciclo. Não reabrir a família diária encerrada em D-052 para calibrar horizontes.

### Placebo: adoto abertura de Y, exigindo que X fosse uma escolha possível

O controle principal deve ser **a mesma conta, já com X, abrindo Y no mesmo sentido sem diminuir X** (variação de X ≤5% em unidades na janela e na confirmação). Exigir o mesmo X/Y, direção, tamanho relativo de Y, regime de funding e tendência prévia comparáveis. Se o operador nunca teve X, ele não teve a opção de abandoná-lo. Executar o mesmo par Y−X hipotético em ambos os grupos. Em paralelo, decompor o resultado entre a perna Y e a perna X evitada. Se só Y explica o lucro, a rotação não comprou informação útil.

Se faltar amostra na mesma conta, declarar falta de suporte; outras contas pareadas são diagnóstico. O placebo antigo entre contas fica secundário. Mesmo assim, abrir Y sem vender X pode significar aumento de risco: controlar exposição anterior e reportar a mudança bruta. Não vender o contraste como causal.

## 2. Que v7 poderia fechar a conta?

O erro seria concluir que 85% de caixa implica sempre Sharpe absurdo. Com meta de 24% simples ao ano, Sharpe líquido de 1,5–2,5 exige volatilidade anual de **16%–9,6%**. Se houver exposição só em 15% do tempo e incrementos independentes, a volatilidade anualizada enquanto ativo teria de ser ~41,3%–24,8%. Com tempo ativo de 20%, ~35,8%–21,5%. Isso pode existir, mas não é grátis. A alavancagem aumenta concentração e risco de gap; o Sharpe não melhora por decreto.

**Único formato que levaria a debate: carteira persistente de preferências relativas com orçamento de giro.** Tratar a troca X→Y como atualização de opinião, não ordem para abrir e zerar em 4 h. Proposta nova, não resgate estatístico da V7-R:

- Nas mesmas quatro moedas, cada conta emite no máximo um voto ativo por vez ao confirmar uma substituição conforme o parecer anterior. A direção é a do par, não o tamanho alavancado. O voto expira em 72 h ou antes se a posição nova cair abaixo de metade do lote aberto ou a antiga for restaurada em ≥80% do corte. Não espelhar estoque anterior à observação.
- A cada 6 h, somar os vetores de votos com pesos iguais, zerando opostos antes de executar. Cada voto acrescenta até 10% de bruto sobre NAV. Não normalizar um voto solitário para ocupar a banca. Teto de 80% bruto e 20% por ativo, reduzindo o vetor inteiro proporcionalmente para preservar soma zero. Com quatro ativos, atingir 80% exige dois longs e dois shorts no teto. Medir o bruto efetivo depois das compensações.
- Limitar entradas e aumentos a 4× NAV por 30 dias móveis, contando o nocional absoluto de risco novo. Reduções obrigatórias não são bloqueadas, mas pagam custos. Exigir o mesmo limite de participação de 10% da profundidade; executar reduções primeiro, sem abrir aposta nua quando faltar a outra perna. Sem sinal, caixa. Nenhum rendimento fictício sobre USDC parado.

**Teste de coerência:** se o bruto médio for 40% e o giro de entrada 4×, a duração implícita é `720 × 0,4/4 = 72 h`. Com prazo máximo de 72 h, isso exige quase nenhuma saída antecipada, salvo renovação líquida de exposição por novos votos. Para sustentar quatro votos de 10% em média, são necessárias pelo menos 40 ativações mensais sem cancelamento. Assim, o ganho de escala só existe se o sinal for **persistente**. Um horizonte maior sem persistência compra ruído.

Com giro de entrada 4× e saída 4×, custo de 1,56% do NAV/mês na base e 4,36% no estresse. Para sobrar 2% líquidos, são 3,56% e 6,36% brutos. Com vol anual de NAV de 12%, o Sharpe líquido exigido é 2; o bruto, **3,56 e 6,36**. Se o sinal bruto só comportar Sharpe 2,5, a 12% de vol sobra **0,5% do NAV/mês para todos os custos**: em 8× de volume bilateral, **6,25 bps por execução**, dos quais 4,5 seriam taxa, restando **1,75 bp para spread, impacto e demais fricções**, antes de funding adverso. Para uma mudança de US$ 1 milhão em uma perna, a trava anterior exige US$ 10 milhões de livro até 15 bps; isso não prova VWAP dentro de 1,75 bp.

**Minha decisão:** nenhuma v7 demonstrou satisfazer ocupação, profundidade e Sharpe juntos. Para a versão persistente, antes de qualquer serviço, exigir exposição média ≥40% com giro de entrada ≤4× e suporte do placebo em ≥70% dos episódios. Se falhar, PARAR nesse mandato. Se passar, ainda exigir que volume × custo medido caiba no orçamento e que a preferência relativa sobreviva até 72 h em janela nova. O gravador permite diagnosticar ocupação; não resolve o custo. A [revisão da v6](../../wiki/teto-estrutural-copy-perps-hyperliquid.md) e D-057 continuam valendo. Não ampliaria o universo depois de ver o resultado.

## 3. Derive: há um vendedor de seguro em potencial, não US$ 24 milhões de lucro

O [plano D-058](../../plans/2026-12-31-opcoes-derive-porta.md) muda minha avaliação: existe razão para medir, não para declarar uma vertical aprovada. A estimativa central de US$ 24 mi em prêmios BTC equivale a 0,42% de todo o prêmio para produzir US$ 100 mil. Mas capturando apenas 5% dos prêmios, seria necessário reter **8,33% dos prêmios vendidos** após indenizações, hedge e custos; com US$ 15 mi, **13,33%**. A 1% de participação e US$ 24 mi, seriam **41,67%**. O denominador relevante é ainda menor se restringirmos a vencimento, strikes e lado acessíveis. Volume negociado inclui fechamentos e revendas, não só seguro recém-emitido.

**Não anteciparia SEGUE.** O item 1 usa o lado baixo da faixa: se a mediana dos limites inferiores for ~US$ 15 mi, não alcança US$ 20 mi; isso sozinho não dá PARAR. Uma foto de US$ 5,1 mi soma até 12 séries. Para um straddle casado, a capacidade por strike e vencimento em nocional de referência é `min(bid call, bid put)`; com asas, incluir os dois asks no mínimo. No cenário mais favorável, US$ 5,1 mi somados em bids suportam no máximo US$ 2,55 mi de referência simultânea, antes das asas, cancelamentos e concentração em formadores comuns. Não se pode inferir renovação diária. O teste de preços precisa de ≥8 pares, e a exceção de feriado segue o plano. Não redefino a porta oficial.

### A conta de risco e captação

O **+1,3%** é conversão do autor do plano a partir de um [estudo Deribit não reproduzido](https://github.com/LeonB1501/crypto-variance-risk-premium), não retorno observado na Derive. O plano registra taxas e funding no estudo, com custo de um dia extrapolado. Não subtrair esses custos duas vezes; reconstruir o bruto ou substituir as hipóteses antigas pela diferença de execução. Assumindo que ±3,6% seja desvio mensal, meses independentes e caixa zero, `√12 × 1,3/3,6 = 1,25` de Sharpe. Para 2% com o mesmo desvio, exigiria 1,92. Não é absurdo pela volatilidade; **falta retorno e sobra cauda**.

| Hipótese otimista: 20% integral, sem despesas, todo lucro elegível | Receita mensal a 1,3% | Capital mínimo do gestor + US$ 500 segundo o plano |
|---|---:|---:|
| US$ 310 mil (maior vault relatado) | US$ 806 | US$ 10.500 |
| US$ 940 mil (todos os 11 juntos) | US$ 2.444 | US$ 10.500 |
| US$ 5 mi | US$ 13.000 | US$ 50.500 |
| US$ 7,69 mi | ~US$ 20.000 | ~US$ 77.423 |
| US$ 10 mi | US$ 26.000 | US$ 100.500 |

US$ 7,69 mi seriam **8,2× todos os vaults e 24,8× o maior**. A conta ignora a parcela da Derive e trata todo o NAV como pagante. Se só capital externo pagar, usar `receita ≈ TVL × fração externa × lucro elegível × 20% × (1 − retenção da plataforma)`. Exemplo de sensibilidade, não tarifa: 99% externo e retenção de 20% levam a ~US$ 9,71 mi e ~US$ 97,6 mil próprios incluindo o adicional. Os 1% podem crescer com a captação, mas os primeiros US$ 10.500 são uma barreira real. Se indisponíveis, **a via nativa falha hoje**, independentemente do backtest. Acesso inicialmente sem KYC não garante ausência futura; titular com poderes amplos, chave de trade, elegibilidade jurídica e saques continuam pendências separadas.

−5,5% é a média dos piores 5% dos meses, não perda máxima. Na média de +1,3%, isso equivale a 4,23 meses de ganho simples; −10% exige +11,11% de recuperação, cerca de 8,2 meses a +1,3% composto constante. A máxima anterior pode impedir cobrança nesse intervalo. Escalar linearmente para 1,54× produziria por hipótese 2% de média, 5,54% de desvio e −8,46% na cauda média, sem melhorar Sharpe e antes da não linearidade da margem. **Não usaria alavancagem para fechar a meta.**

Um ponto de vol em straddle ATM de 30 dias, perto do forward, vale aproximadamente `2 × φ(0) × √(30/365) × 0,01 ≈ 0,229%` do nocional de referência, na aproximação de Black–Scholes. Um ponto adicional de concessão na venda pode levar 1,3% a ~1,07% a 1×, tudo mais constante, exigindo ~US$ 9,34 mi de TVL. Dois pontos levariam a ~0,84% e ~US$ 11,9 mi. Não somar a diferença entre bolsas e o desconto ao mark se medirem a mesma fricção. Vega das asas muda a conta.

IV 58 versus RV 86 em datas e fontes diferentes é alerta, não PnL. Mesmo em janelas alinhadas, a venda com hedge depende da variância realizada ponderada pela gamma ao longo do caminho, saltos, skew, base e financiamento. Não multiplicar 28 pontos pela vega inicial para declarar perda realizada.

### Uma única regra que eu levaria a pré-registro, se a D-058 passar

**BTC, venda mensal ATM com asas simétricas em strike e hedge discreto. Sem filtro de IV nesta primeira tentativa.** O corte 48 e a constatação sobre regimes vieram de dados já vistos. Selecionar alta IV agora reduz ocupação e pode selecionar crises. Com metade dos meses ativos, seriam necessários 4% por mês ativo para tirar 2% sobre o calendário, se caixa render zero. Testaria diretamente o preço de comprar proteção.

1. **Janela:** jan/2022–dez/2026, 60 ciclos mensais entre vencimentos-padrão consecutivos, primeiro iniciado no vencimento de dez/2021. Fixar calendário e exposição antes de consultar retornos. Um ciclo por vez. Na primeira hora inteira após o vencimento anterior, escolher o próximo mensal, strike `K` mais perto do forward, empate pelo menor. Vender uma call e uma put em K; comprar put e call mais próximas de 90% e 110% de K, respectivamente, sem ultrapassar 10% de largura em cada lado (arredondar para dentro). Mesma quantidade e vencimento. Exigir quatro strikes/pernas negociáveis conforme a estrutura, com dois strikes centrais iguais. Sem livro elegível, caixa; falta de histórico é lacuna, não caixa.
2. **Convenção 1×:** quantidade de BTC por perna `Q = NAV inicial do ciclo / spot inicial`, arredondada para baixo. Cada perna tem 1× de referência, logo 2× vendido e 2× comprado em nocional de opções; não chamar a soma de 1×. US$ 5 mi exigiriam US$ 10 mi de bids centrais e US$ 10 mi de asks de asas na abertura mensal. A primeira foto agregada já não comporta essa entrada de uma vez. Executar o mesmo lote proporcionalmente à menor profundidade das quatro pernas, limitado a 10% do tamanho simultâneo disponível por perna até 2 pontos adversos de IV; sobra em caixa, sem completar com fills futuros. **É um teste deliberadamente severo da versão de lote único.** Nessa foto, mesmo a cota superior de US$ 255 mil de referência ocuparia só 5,1% de US$ 5 mi. Para uma escada diária seria preciso outro desenho e medir reposição; não inferi capacidade mensal dessa foto.
3. **Execução e risco:** preço bid para vendas e ask para asas, VWAP para Q, proteção comprada antes da venda; contabilizar falhas, sobras e desfazer pernas não casadas. Hedge no perp BTC a cada 6 h para zerar delta do conjunto usando apenas superfície disponível, pagar execução, funding, margem e liquidação conforme a venue. Fechar hedge na liquidação. Medir NAV em USDC, convertendo corretamente contratos e colateral da Deribit. As asas limitam a perda terminal **das opções** a `Q × maior largura − crédito líquido` para payoff linear em USD. Não limitam o prejuízo do hedge dinâmico, liquidação antes do vencimento, descasamento ou falha da plataforma. Estressar gap instantâneo ±30%, IV +40 pontos e 12 h sem hedge, inclusive ida e volta, em cada abertura. Não presumir sobrevivência pela fórmula terminal.
4. **Duas evidências distintas:** cinco anos da Deribit podem testar o mecanismo de risco, não o histórico de capacidade da Derive. Separar resultado por unidade com custos transferidos e simulação de capacidade com livros contemporâneos da Derive. Não aplicar uma foto de hoje a 60 meses como se fosse observado. Exigir bids/asks das asas, margem e hedge históricos para chamar o replay de executável; se só houver marks, INCONCLUSIVO para execução. Estresse de execução: piorar cada perna em mais 1 ponto de IV e dobrar o custo de cruzar o perp, sem dobrar a taxa oficial. Relatar PnL semanal marcado, máxima queda, média dos três piores meses e receita com máxima anterior e divisão real da plataforma. Cinco anos já conhecidos pela literatura são diagnóstico retrospectivo, não confirmação independente.
5. **Minha régua proposta, distinta de D-058:** avaliar US$ 5 mi como mandato fixo. PARAR como negócio se mesmo o cenário otimista integral a 1× não produzir US$ 100 mil/mês médios depois de execução, se houver liquidação no replay/estresse ou drawdown marcado >15%. Dados essenciais ausentes ou capacidade não demonstrada: INCONCLUSIVO, sem avançar para capital. SEGUE somente para validação prospectiva se, além dessas condições, a simulação limitada por tamanho gerar ≥US$ 20 mil/mês médios efetivos ao gestor após retenção e máxima anterior, cotista positivo em ambas as metades e PnL positivo sob custo estressado. São tolerâncias de descarte, não garantia contra quebra. Não trocar o TVL ou retirar as asas após ver o resultado.

**Antes de gastar nos cinco anos:** se o lote mensal não cabe, reter apenas o estudo de risco como pesquisa, ou nem iniciá-lo. O plano D-058 mede capacidade **por dia**. Uma implementação diária de 1/30 da referência de US$ 5 mi precisaria de ~US$ 167 mil por perna por dia, ~US$ 333 mil nos dois bids centrais antes das asas. Sob participação de 10%, precisa de ~US$ 3,33 mi de bids **casados** e outros ~US$ 3,33 mi de asks nas asas por dia, em séries adequadas. Isto explica por que uma única foto de US$ 5,1 mi pode ser encorajadora para uma escada e insuficiente para o lote. Não escolher a cadência pelo melhor PnL. Se a pergunta comercial for desde o início uma escada, fixá-la **em vez** do lote antes do primeiro backtest, não rodar os dois e eleger o vencedor.

### Volume grande, vaults pequenos: o que identificamos?

São três mercados: negociação de opções (fluxo mensal), profundidade de bids (estoque instantâneo cancelável) e delegação de capital (estoque persistente em vaults). Não há conversão mecânica entre eles. Profissionais podem negociar com margem própria ou via blocos sem comprar cotas. Pouca oferta, produto recente, exposição direta, acesso, custo de confiança e histórico ruim são explicações concorrentes. **Não há prova de monopólio disponível nem de rejeição dos depositantes.** Há uma base de comparação comercial muito desfavorável.

O diagnóstico que separa hipóteses é observar, se futuramente autorizado, aportes líquidos externos **sem PnL e sem aportes do gestor**, depósitos retidos por 90 dias, limites de captação, concentração e vaults encerrados. Vaults antigos, abertos e rentáveis que não atraem terceiros sugerem gargalo de distribuição. Vaults consistentemente lotados com depósitos externos independentes e pouca oferta sugerem restrição de capacidade. Sem dados de limites e fluxos, a foto dos 11 não decide. A [D-055](2026-12-30-aero-cota-report.md) já mostrou o custo de confundir receita do mercado com retorno da cota.

## Voto final

**V7-R curta: PARAR como motor autônomo nas premissas apresentadas.** Aceito o placebo e a porta de Sharpe, reforçada pela conta bruta. A única discussão que preservaria é persistência com giro baixo, após 21/01. **Derive: aguardar os quatro itens oficiais; se passarem, testar primeiro o tamanho casado das opções e a economia da cota.** A 1×, US$ 20 mil não são matematicamente impossíveis, mas o cenário de referência já exige mais de oito vezes o TVL nativo relatado e não demonstra sobrevivência. A melhor razão para estudar a Derive é haver um comprador de proteção identificável. A melhor razão para não construir o vault ainda é não sabermos se existe comprador da cota.
