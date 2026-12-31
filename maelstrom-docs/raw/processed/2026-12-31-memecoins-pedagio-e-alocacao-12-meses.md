# Memecoins, pedágio e os próximos 12 meses: onde o dinheiro realmente fica

**31/12/2026 · Sexto parecer independente, a pedido do fundador.** Base: [decisões D-001–D-059](../../DECISIONS.md), [índice](../../index.md), os pareceres de [30/12](2026-12-30-maelstrom-restricoes-vaults-pumpfun.md) e [31/12](2026-12-31-v7-copy-e-novos-vetores-defi.md) ([tréplica](2026-12-31-debate-v7r-sharpe-e-derive.md)) e leitura pública na web feita hoje (fontes no fim). Nenhuma coleta, RPC ou API de mercado foi consultada. Tudo aqui é sugestão: não altera decisão selada, não aprova teste, código nem capital.

**Sobre os números externos:** vêm de artigos e painéis de terceiros, com datas e métodos diferentes. Trato todos como ordem de grandeza a verificar; onde a fonte é fraca, digo. As probabilidades da Missão 3 são opinião minha, não medida.

**Corrigenda (mesma data):** a Ideia 1 foi descartada pelo fundador (D-028). Na Ideia 2, o bolo de devolução aos makers e o hedge em perpétuo estavam errados; a conta corrigida está no [parecer seguinte](2026-12-31-quinto-cerebro-motores-fora-da-caixa.md).

## Resposta em uma página

1. **Memecoins estão fechadas nas três caixas.** Um estudo com 655.770 lançamentos mostra que quem compra na curva da Pump.fun paga entre 16% e 47% acima do valor justo da aposta, antes de qualquer taxa. Quem ganha é quem entrou no bloco zero, e esse lugar é do criador e do bundle dele. Vault não tem função ali, porque o capital não é o recurso escasso.
2. **Não trago motor de Vault novo.** As 58 decisões cobriram todas as famílias de prêmio que conheço. As duas que ainda pagam alguma coisa (salto de preço e seleção adversa) já estão nos seus dois testes vivos, Derive e HIP-3.
3. **O que nenhum parecer anterior olhou é o pedágio.** Todos procuraram retorno sobre capital, porque até a D-059 produto estava fora. Os *builder codes* da Hyperliquid pagaram entre US$ 16,7 e 18 milhões nos 30 dias até 25/12. US$ 20 mil por mês são 0,12% disso, sem precisar de alpha nem de TVL.
4. **Eu poria 80% da energia numa ferramenta com builder code para trader sistemático**, vendida pela reputação do seu próprio cemitério de testes. Os 20% restantes só terminam o que já está rodando. Chance que eu dou de cruzar US$ 20 mil em 12 meses: perto de 10% nesse caminho, contra 2% a 3% em qualquer Vault isolado.
5. **Abandonaria hoje:** memecoins inteiras, a `v7` persistente, Boros/Spectra/Exponent/RateX e qualquer vertical nova de LP ou yield.

## Missão 1 — Memecoins fora de copy trading

### A conta que decide

A curva da Pump.fun é uma aposta com preço público. Ela começa com 30 SOL virtuais e gradua com 115 (cerca de 85 SOL reais comprados). O preço é proporcional ao quadrado do SOL virtual, então quem compra no ponto `v` e vende na graduação multiplica o dinheiro por `(115/v)²`. A compra só empata se a chance de graduar for pelo menos `(v/115)²`.

Marino, Naviglio, Tarantelli e Lillo mediram essa chance em todos os lançamentos de setembro de 2025:

| SOL virtual na curva | Chance medida de graduar | Chance necessária para empatar | Resultado esperado de comprar e segurar |
|---:|---:|---:|---:|
| 50 | 10,0% | 18,9% | −47% |
| 80 | 35,4% | 48,4% | −27% |
| 100 | 63,8% | 75,6% | −16% |

A última coluna é minha conta, supondo que o token que não gradua vale zero e que não há taxas. As duas suposições erram em sentidos opostos: dá para vender um pouco na descida, mas a curva cobra cerca de 1,25% por lado (a confirmar) e a saída depois da migração é pior que o preço de graduação. Os autores chamam a comparação de qualitativa. Mesmo assim o tamanho do desconto é grande demais para ser ruído.

**Leitura:** o comprador da curva paga um prêmio de loteria. O lado que recebe esse prêmio é quem vende na curva, e só vende barato quem comprou antes. Um levantamento pequeno de outubro de 2026 (138 graduações) achou que 46% delas tiveram metade ou mais da oferta comprada no bloco de criação pelo criador ou por carteiras do mesmo bloco, e que 42% graduaram em até dois blocos. O assento lucrativo é o do criador com bundle. Isso bate com o que você mediu na PumpSwap: *spray bots*, bundles falsos e carteiras descartáveis.

### As três caixas

**1. Vault de US$ 3–10 milhões: fechada.** Comprar 0,5 SOL com 80 SOL virtuais já move o preço em cerca de 1,25%. A posição dura minutos (mediana de 8 minutos até graduar, nas graduações não imediatas). Com cerca de 944 graduações por dia em novembro e pouco mais da metade orgânica, o capital que cabe girando é de dezenas de SOL. US$ 100 mil de lucro por mês são cerca de 1.600 SOL (com SOL perto de US$ 62, preço não confirmado). Um Vault teria mais de 99% do dinheiro parado.

**2. Capital próprio pequeno: uma única mecânica, e eu não a testaria agora.** O estudo acima achou duas condições em que a curva chega perto do empate: tokens com pouca atividade de bots e tokens dos dez criadores mais bem-sucedidos, estes só no fim da curva, com amostra pequena e um texto que se contradiz na conclusão. O teste gratuito seria repetir a tabela num mês novo, com o histórico do criador medido só até a data, taxa de 1,25% por lado e saída no preço real depois da migração.

Teto otimista: uns 1.400 tokens por dia chegam a 80 SOL virtuais (conta grosseira, misturando fontes de datas diferentes). Um filtro que escolha 10% deles, com 0,5 SOL cada, movimenta 2.100 SOL por mês. Se o filtro transformasse −27% em +5% líquidos, seriam 105 SOL por mês, cerca de US$ 6,5 mil. Dobrar a seleção e o tamanho leva a uns US$ 25 mil, com o dobro do impacto. É a mesma ordem do teto de 76 SOL por mês que você achou na cópia da Meteora, e exige um ganho de seleção de 32 pontos que ninguém demonstrou. Também exige infraestrutura paga para chegar antes dos outros filtros, o que quebra sua regra de porta gratuita.

**3. Vender pás em memecoins: faz mais sentido que operar, mas não para você.** Os terminais ficam com o pedágio: fotos de 2026 mostram Axiom perto de US$ 560 mil e GMGN perto de US$ 336 mil de receita num dia. US$ 20 mil por mês seriam uns 0,05% desse bolo. O problema é a porta de entrada: a liderança trocou de mãos três vezes em 2026 (Axiom, FOMO, o terminal da própria Pump.fun), sempre entre times financiados que disputam velocidade de inclusão e devolução de taxa a influenciadores. Seu diferencial de auditor seria segurança, e o usuário desse mercado já mostrou que escolhe velocidade. Há ainda o fato de que a receita sai de um jogo em que o usuário mediano perde.

**Veredito:** encerraria memecoins de vez, nas três caixas.

## Missão 2 — O que ninguém enxergou

### Por que não há motor novo de Vault

Capital com código público só é pago por carregar um risco que alguém quer transferir. As famílias de prêmio são poucas, e o seu registro já passou por todas:

| Família de prêmio | O que o registro mostrou |
|---|---|
| Carrego (funding, base) | 5,9% ao ano; arbitragem entre bolsas caiu de 25,7% para 5,3% |
| Prazo e fila | Deságio de fila encerrado (D-033); pontes pequenas e concentradas (D-058) |
| Crédito | Spread P2P exigiria US$ 60 milhões casados |
| Subsídio de emissão | Aero: AERO cobre 1,13× a perda, cota abaixo de segurar |
| Informação (copiar) | PumpSwap 0/60; Polymarket −1,41¢; `V7-R` exige Sharpe bruto de 12,9 |
| Seleção adversa (prover liquidez) | Meteora e primos mortos; **HIP-3 em teste (D-050)** |
| Salto e volatilidade | **Derive em teste (D-058)** |

Não conheço uma oitava família. O que sobra são lugares novos para os mesmos prêmios, e eles comprimem em meses. Seria teatro eu apresentar um Vault inédito.

O excedente fica com dois grupos: quem tem o primeiro bloco e quem cobra o pedágio. O primeiro não se compra. O segundo passou a ser aberto a qualquer um.

### Ideia 1 — Cobrar pedágio com builder code, vendendo a própria bancada de testes

**O que é.** Uma ferramenta sem custódia para o trader sistemático da Hyperliquid, que roda regras na conta do próprio usuário por uma carteira de agente (que o protocolo já impede de sacar) e cobra 1 a 2 bps por negócio via builder code. O conteúdo da ferramenta é o que você já construiu para matar hipóteses: universo com as 58 moedas deslistadas, histórico de funding, custo realista de maker e taker, registro da regra antes do teste e as estratégias do cemitério como modelos com números honestos.

**Por que você.** Seus próprios relatórios mostram a dor: o momentum M2 dá +1,1% ao ano pagando taker e +14,8% como maker; a arbitragem de funding dá +17,0% contra no máximo +8,8%. Você é o cliente. E o registro de 58 decisões com regra publicada antes do dado é uma prova que concorrente não copia numa semana.

**A conta adversária.**

- **Bolo:** US$ 16,7 a 18 milhões em 30 dias (até 25/12), contra US$ 10,2 milhões em setembro. Mais de 1.400 códigos registrados.
- **Concentração:** até julho, 15 códigos tinham 82% de tudo; os outros 1.396 dividiam US$ 16 milhões acumulados. Carteiras (Phantom, MetaMask, Trust) e a fomo puxam o crescimento. A cauda é quase toda zero.
- **O molde que serve:** ferramentas de execução para quem opera muito. Mass: 1.054 usuários, US$ 1.395 por usuário. Insilico: 3.339 usuários, US$ 1.113 por usuário, cobrando perto de 1 bp. Carteiras de varejo ficam entre US$ 69 e US$ 354 por usuário. São valores acumulados, não anuais.
- **Quanto preciso:** US$ 240 mil por ano. A 1 bp, US$ 200 milhões por mês de volume; a 2 bps, US$ 100 milhões. Com usuário pesado rendendo US$ 500 a 1.000 por ano, são 240 a 480 usuários ativos.
- **Comparação:** o caminho da Derive precisa de 8 a 13 vezes o TVL de todos os vaults nativos de lá, mais um retorno de 1,3% ao mês que se mantenha. Aqui preciso de algumas centenas de usuários e de alpha nenhum.

**Por que os grandes não esmagam.** Esmagam em funcionalidade: Insilico, Tread, Katoshi e Minara já existem, e Freqtrade e Hummingbot são gratuitos. O que não copiam é o histórico auditável e os dados com as moedas mortas. É uma vantagem de nicho, e eu não a chamaria de fosso.

**Riscos mortais, em ordem.**

1. **O cliente é o mais sensível a taxa que existe.** O trader sistemático sabe quanto 1 bp custa. Se ele não pagar, não há negócio.
2. **Suporte e falha de execução.** Rodar a estratégia de terceiros gera chamado e responsabilidade quando o robô erra. Isso bate de frente com "sem trabalho manual recorrente".
3. **Não é crescimento sozinho.** O tempo até o primeiro valor passa de dez minutos e não há efeito de rede. Pelo critério de PLG que usei (skill `revenue-centric-design`), isso reprova como produto que se espalha por conta própria: a distribuição vai depender do seu conteúdo no X toda semana.
4. **Dependência da plataforma** e enquadramento jurídico. Marketing em português para residentes no Brasil é o critério clássico de alcance da CVM; não faria sem a validação que você já previu na D-036.

**Teste mata-rápido (1 a 2 horas, gratuito).** Abrir a página de builders da Hyperliquid na DefiLlama ou o ranking mensal do HyperTracker e contar, fora dos 15 maiores, quantos códigos tiveram receita de 30 dias de US$ 20 mil ou mais e de que tipo são. Regra proposta, a fixar antes de olhar: **SEGUE** se houver 10 ou mais, e ao menos 3 forem ferramentas de nicho sem base de usuários herdada; **PARAR** se forem menos de 5 ou só carteiras e corretoras. Eu não olhei essa lista, de propósito.

**Segunda porta (30 dias, custo zero): lista de espera com volume auditável.** O interessado assina uma mensagem com o endereço da Hyperliquid. O volume de 30 dias de cada endereço é público, então a lista vale `Σ volume × taxa pretendida`, em dólares por mês, sem depender de promessa. Regra proposta: 75 carteiras ou mais e potencial de US$ 40 mil por mês em 30 dias desde o primeiro post, sem anúncio pago; senão, PARAR. Três variantes entram juntas e vence a de maior volume, sem escolha depois: (a) executor de regras com modelos do cemitério; (b) índice de traders sem custódia, só se a `v6` não der negativo em 19–21/01; (c) rebalanceador maker para líder de vault.

### Ideia 2 — Maker com hedge nas binárias rápidas de cripto (convicção média-baixa; não é Vault)

**O que é.** Cotar os dois lados dos mercados de "sobe ou desce" de 5 e 15 minutos de BTC e ETH na Polymarket, travando o risco com perpétuo. Segundo uma análise on-chain, esses mercados cobraram US$ 15,0 milhões de taxa em janeiro e US$ 29,3 milhões em fevereiro de 2026, e a taxa das de 15 minutos é devolvida inteira aos makers. Não confirmei o escopo exato dessa tabela.

**Por que não está no cemitério.** A D-036 mediu recompensas "fora de cripto" (US$ 69 mil por dia) e morreu porque o salto de preço não tinha hedge. Aqui o bolo é da ordem de dez vezes maior e o salto tem hedge líquido. É o cruzamento das suas duas frentes vivas: precificar opção (D-058) e prover liquidez (D-050).

**A conta adversária.** O contrato vence em minutos, então US$ 100 mil giram centenas de vezes por dia. O capital não é escasso e um Vault de milhões não tem papel: é operação própria ou um *Spoke* pequeno nos termos da D-039. Como operação própria, US$ 20 mil por mês seriam cerca de 0,1% do bolo de devoluções. O risco mortal é latência: a taxa foi criada justamente porque robôs rápidos acertam a cotação parada de quem é lento, e os makers atuais são firmas profissionais. A segunda praça, HIP-4, negociou US$ 122,6 milhões em 30 dias com um único criador de mercados, e criar mercado lá exige 500 mil HYPE.

**Teste mata-rápido (2 horas, com as ferramentas da D-025).** Numa semana de negócios públicos desses mercados, somar por carteira maker o resultado 60 segundos depois do negócio mais a devolução. Mesma régua da D-050: **SEGUE** só se os makers fora dos cinco maiores somarem lucro líquido equivalente a US$ 1 milhão por mês ou mais; **PARAR** se o lucro estiver todo nos cinco maiores ou for negativo fora deles.

## Missão 3 — Alocação dos 12 meses

| Frente | Teto que as suas próprias medidas permitem | Minha chance de cruzar US$ 20 mil/mês |
|---|---|---:|
| (A) Vault na Derive | US$ 2,55 milhões casados × 1,3% × 20% = **US$ 6,6 mil por mês** | ~2% |
| (B) Motores na Hyperliquid | `v7` persistente sobra 1,75 bp para impacto; HIP-3 é disputa de latência | ~2–3% |
| (C) Pedágio com builder code | 0,12% de um bolo que cresceu mais de 60% em três meses | ~10% |
| (D) Troca de taxas (Boros e similares) | Mesmo spread de funding que já comprimiu para 5% | ~1% |

**80% em (C).** O argumento é de contagem: o Vault precisa de dois milagres ao mesmo tempo, um retorno que sobreviva e milhões de desconhecidos. A ferramenta precisa de um, distribuição, e a D-059 acabou de liberar o único canal que você tem.

**20% para terminar o que já roda, sem abrir nada:** leitura da Derive (D-058), foto do HIP-3 em 02–06/01, leitura de `v5b` e `v6` em 19–21/01. Custam quase zero e viram conteúdo, seja qual for o resultado. Se a Derive passar, ela é complemento de até um terço da meta, e não o plano. A Ideia 2 só entra se a ferramenta morrer nas portas.

**Abandonar hoje:**

- **Memecoins**, nas três caixas.
- **`v7` persistente.** Dos 6,25 bps por execução, 4,5 são taxa. Não abriria depois de 21/01.
- **Boros, Spectra, Exponent, RateX.** São derivativos do mesmo spread que deu 5,9% e 5,3% ao ano, contra mesas que fazem isso com custo menor. Fazer US$ 100 mil por mês com US$ 5 milhões exigiria alavancar a taxa várias vezes, com o risco de cauda que o INIT a −102% ao ano já mostrou.
- **Toda vertical nova de LP ou yield** e qualquer Vault que precise de mais de US$ 3 milhões de terceiros antes de existir audiência.

**Calendário com portas (proposta):**

| Quando | Porta | Se falhar |
|---|---|---|
| Primeira semana de janeiro | Contagem de builders (1–2 h) | Encerrar a Ideia 1, rodar o teste da Ideia 2 |
| Até 31/01 | Lista de espera com volume auditável | PARAR; não construir |
| Até fim de março | Dez usuários reais pagando taxa desde o primeiro dia | PARAR |
| Fim de abril | US$ 2 mil por mês de taxa | Encerrar |
| Fim de julho | US$ 8 mil por mês | Decidir na ocasião |

**Três coisas que eu diria olhando no olho:**

- **Você fez 58 testes de oferta e nenhum de demanda.** Matar hipótese de retorno virou a parte confortável. O que nunca foi testado é se alguém paga.
- **Mesmo no melhor caminho, o mais provável é não cruzar US$ 20 mil em 12 meses.** Dez por cento é o que eu consigo defender.
- **Sua renda de maior valor esperado é auditoria e bug bounty,** que você excluiu por ser trabalho manual. Respeito a escolha, mas ela é o custo real desse plano, e serve de pista se o caixa apertar.

## Divergências com decisões seladas

Este parecer não resolve nenhuma delas; só as aponta.

- **D-028** fixou o foco em motor de retorno, e não em produto. A Ideia 1 é produto. Segui-la pede decisão nova e explícita.
- **D-007/D-009** mantêm o projeto encerrado e restrito a triagem gratuita. As duas portas da Ideia 1 cabem nisso; construir a ferramenta não cabe.
- **D-001** define o Maelstrom como copy trading de memecoins. Recomendo encerrar memecoins, o que é coerente com a D-007 mas muda o objeto do projeto.
- **D-057** deixou a `v7` possível. Recomendo não abrir; a decisão continua sua.
- **D-039** guarda o *Spoke* da Polymarket para depois de 21/01, fora de cripto. A Ideia 2 é outra pergunta e precisaria de plano próprio.

## Fontes externas

- Curva da Pump.fun: [Marino et al., arXiv 2602.14860](https://arxiv.org/abs/2602.14860); [estudo de graduações de out/2026](https://memefees.com/research/pump-fun-graduations-2026); [por que as taxas de graduação divergem](https://datastore.sh/blog/pumpfun-data); [mecânica da graduação](https://soltidy.com/blog/pump-fun-graduation-explained); [taxa de graduação e BOOST](https://www.theblock.co/news/defi/2026-07-29-pump-fun-token-graduation-rate-jumps-boost-changes-launch-incentives-409815); [estatísticas de ago–nov/2026](https://jumpbit.io/en/resources/research/pump-fun-statistics-launches-graduation-rate-survival).
- Terminais: [GMGN × Axiom](https://cryptobriefing.com/gmgn-overtakes-axiom-24-hour-revenue/); [FOMO × Axiom](https://cryptobriefing.com/fomo-surpasses-axiom-solana-trading-volume/); [Pump.fun × Axiom](https://cryptobriefing.com/pumpfun-overtakes-axiom-top-solana-terminal/).
- Builder codes: [receita de 30 dias em dez/2026](https://cryptobriefing.com/hyperliquid-builder-fees-top-100-million/); [1.411 códigos e os 15 maiores](https://coinmarketman.com/blog/why-1-400-builder-codes-split-scraps-while-15-earn-millions--en/); [ranking de US$ 90 milhões](https://coinmarketman.com/blog/90m-in-builder-fees-the-hyperliquid-leaderboard-ranked--en/); [painel da DefiLlama](https://defillama.com/protocols/hyperliquid-builder/hyperliquid-l1).
- Binárias: [taxa e devolução nas de 15 minutos](https://www.theblock.co/news/business/2026-01-06-polymarket-adds-taker-fees-to-15-minute-crypto-markets-to-fund-liquidity-rebates-384461); [volume e taxas por mês](https://www.bitquery.io/investigations/polymarket-five-minute-casino); [mercados rápidos](https://dune.com/blog/polymarket-fast-markets); [volume da HIP-4](https://www.totalis.trade/blogs/hyperliquid/hip-4-volume); [exigência de 500 mil HYPE](https://www.theblock.co/post/408875/hyperliquid-hip-4-permissionless-deployment); [taxas de builder na Polymarket](https://docs.polymarket.com/builders/fees).

**Skills usadas:** `meme-coin-audit` (taxonomia dos vetores de extração em lançamentos) e `revenue-centric-design` (nicho, condições de PLG, cobrar desde o primeiro usuário), esta só na Ideia 1: o autor dela proíbe o uso em apostas, então não a apliquei a memecoins nem às binárias.
