# Maelstrom — o que um vault pequeno consegue comprar que um bot sem inventário não consegue?

30/12/2026 · Parecer independente para o fundador. Discussão baseada no [registro de decisões D-001 a D-050](../../DECISIONS.md), no [índice](../../index.md), nos relatórios locais citados e nas premissas fornecidas pelo fundador. As regras abaixo são propostas para discussão, não pré-registros aprovados. Não consultei serviços externos, RPC, OCI ou agendamentos. Os nomes de contratos e eventos externos são pistas para conferência futura de versão e implantação, não uma certificação de disponibilidade atual.

## Veredito

**Eu retiraria a captura de rotas da Jupiter do primeiro lugar que lhe dei na [quarta visão](2026-12-30-meteora-quarta-visao.md).** Há uma saída matemática para a pinça, mas ela exige simultaneamente fluxo incremental, pouca seleção adversa e capital paciente. Não encontrei evidência dessas três coisas juntas. Manteria D-048 encerrada.

**Não considero o copy trading inteiro saturado.** O que vejo em dificuldade é comprar, com atraso, a mesma exposição de quem apareceu no ranking. O ângulo que ainda me interessa é copiar uma decisão cujo significado muda conforme a outra operação que a carteira poderia ter feito. Um exemplo concreto: em vez de simplesmente encerrar um short, o trader paga para ficar comprado mesmo depois de cumprir sua necessidade de hedge. Dá para procurar essa escolha sem adivinhar quem ele é.

Fora de copy, minhas duas primeiras perguntas seriam: **quanto o protocolo paga a quem se compromete a absorver liquidações antes da crise?** E **quanto paga a quem aceita receber inventário que não pode ser convertido atomicamente?** A primeira leva aos Stability Pools da Liquity V2; a segunda, a leilões recorrentes de receitas de protocolos. A segunda tem uma variante sem inventário que eu usaria como teste de concorrência, não como premissa de lucro.

Nenhuma das três tem hoje uma trajetória demonstrada até US$ 20 mil/mês sob todas as restrições. O objetivo de 48 horas é descobrir se alguma merece sequer um estudo maior. Se a exigência for comprovar agora distribuição orgânica, rendimento e acesso sem KYC, minha lista de aprovadas é vazia.

## 1. Jupiter: a pinça é real, mas a unidade de medida importa

### Taxa por swap não é perda por depósito

Na [D-043](2026-12-29-meteora-confirmacao-report.md), a variação de preço foi −1,03% em outubro–novembro e −0,82% no recorte de dezembro, **por SOL depositado**. Isso não é uma estimativa isolada de LVR. LVR mede o custo relativo a uma carteira de referência que rebalanceia a preços externos. O componente observado também pode conter direção, tempo de inventário e convenção de marcação. Não o descontaria outra vez como LVR.

Seja `D` o depósito e `V*` a soma, em cada swap e bin, do volume executado multiplicado pela nossa participação efetiva ali, convertido a SOL na hora. Seja `f` a taxa média efetivamente destinada ao LP sobre esse volume. A conta diagnóstica é `resultado/D ≈ f × V*/D − perda de preço/D − outros custos/D`. Não é o volume total do pool dividido pelo nosso depósito.

Mantendo **apenas como estresse** os 1,14% de perda e custos de outubro–novembro (1,03 + 0,06 + 0,05), sem assumir que se repetem na faixa barata:

| Taxa efetiva para o LP por volume | Volume atribuído ao LP necessário por depósito só para empatar |
|---:|---:|
| 0,10% | 11,40× |
| 0,25% | 4,56× |
| 1,00% | 1,14× |
| 2,00% | 0,57× |
| 5,00% | 0,228× |

Se parte da taxa vai ao protocolo, o giro necessário para uma mesma taxa anunciada sobe. Se a taxa varia por bin, some a receita por execução. **O giro aqui ocorre dentro da posição**, diferente de sacar e redepositar o mesmo SOL várias vezes por mês. Uma posição unilateral pode trocar uma vez e ficar presa no token; não se pode presumir 11 passagens pelo mesmo capital. Por outro lado, um bin que alterna compras e vendas pode girar várias vezes. É por isso que “0,25% é menor que 1%” não basta para rejeitar a faixa barata.

### Taxa alta: a Jupiter compara o próximo pedaço da ordem

Para uma venda de token por SOL, em unidades comparáveis, a rota tem de oferecer mais SOL líquido. A comparação simplificada de um lote é `P_M × (1 − f_M) × (1 − impacto_M)` contra o equivalente da concorrente. Vale usar a cotação efetiva após taxas, contas, passos intermediários e custos, sem descontar a taxa duas vezes.

Com preços iniciais iguais e impacto marginal desprezível na Meteora, a concorrente precisa sofrer impacto marginal superior a `1 − (1 − f_M)/(1 − f_R)`. Usando **as taxas da pergunta**, não tarifas vigentes verificadas:

| Meteora | Concorrente | Impacto marginal mínimo na concorrente |
|---:|---:|---:|
| 2% | 1,25% | 0,76% |
| 2% | 0,25% | 1,75% |
| 5% | 1,25% | 3,80% |
| 5% | 0,25% | 4,76% |

**Existe uma brecha:** se o roteador puder dividir a ordem, a Meteora pode ganhar só o trecho final. Numa pool de produto constante com reserva de entrada `X`, preço marginal relativo após vender `x` é aproximadamente `1/(1+x/X)²`, ignorando taxas no deslocamento. No caso 2% contra 0,25%, o limiar aparece perto de `x/X = 0,89%`. O impacto **médio** até aí é só ~0,88%. Portanto não é necessário um despejo de 4% para haver alguma rota. Isso é um exemplo matemático, não uma descrição do algoritmo atual da Jupiter.

**O que quebra minha tese anterior:** o último pedaço tem pouco volume; a primeira parte já foi executada contra outra fonte. E se o melhor preço marginal da Meteora já perde por taxa, adicionar mais quantidade ao mesmo preço não melhora o primeiro centavo. Só muda a profundidade e os bins alcançados. Uma rota nova também pode remunerar os LPs antigos sem pagar o bastante a quem a tornou viável.

### O critério que decide se a cauda da ordem é boa

Suponha que o vault compre 100 tokens com SOL de um vendedor. Ele desembolsa 100 SOL líquidos de taxas recebidas. Se a saída executável independente um minuto depois vale 98 SOL, perdeu 2 SOL apesar de ter vencido a rota. Se a saída vale 100,30, ganhou 0,30 antes de rede. **A métrica é o valor de revenda do inventário adquirido menos o desembolso líquido, por unidade de capital e tempo.** A taxa já incluída no desembolso não entra outra vez. Uma marca a 60 s é diagnóstico, não saída garantida.

Há vendas grandes não informadas: rebalanceamento, resgate ou necessidade de caixa. Mas o fato de uma ordem ser grande não identifica sua origem. A própria venda desloca o preço nas outras DEXs; usar a cotação anterior da concorrente como saída cria lucro fictício. Seria preciso reconstruir as duas rotas após o mesmo fluxo, a resposta de arbitradores e a participação concorrente por bin. O [modelo contrafactual do projeto](../../wiki/simulacao-contrafactual.md) já distingue impacto local de trajetória alterada.

Em particular, minha conta antiga de aumentar volume em 30% e deixar a perda fixa em 1,03% era só uma sensibilidade. Se taxas e perda de preço escalarem ambas por `1,30/1,10`, restam `(1,29% − 1,03%) × 1,30/1,10 − 0,11% ≈ 0,197%`, contra 0,385% na conta otimista. Isso já fica abaixo dos 0,20% exigidos pelo exemplo antigo, **ainda com US$ 100 mil próprios**, que você não tem. E o fluxo marginal pode ser pior que a média. A [D-048](2026-12-30-meteora-taxa-recente-report.md) é um alerta, não uma estimativa causal dessa elasticidade.

**Conclusão:** a faixa barata depende de reciclar inventário várias vezes com pouca perda. A cara pode receber sobras de ordens médias, mas ganhá-las é uma vantagem para o vendedor, não necessariamente para o LP. Um flashloan não atravessa swaps futuros de terceiros. Capturar uma diferença já executável dentro da própria transação vira arbitragem atômica, a competição que você excluiu. Eu não gastaria os dois dias aqui.

## 2. A conta que muda a ordem das oportunidades

Quero medir **US$ 20 mil/mês para o fundador**, não US$ 20 mil de PnL em um fundo de terceiros. Uso dólares como unidade e 20% de performance como hipótese comum de comparação, não como tarifa disponível em todo protocolo. Sem taxa fixa, sem participação própria relevante e sem despesas do gestor:

`receita = participação na performance × lucro elegível acima da máxima anterior`.

| Resultado mensal do capital antes da performance, já líquido de execução | Capital próprio para US$ 20 mil | TVL de terceiros a 20% | TVL a 10% |
|---:|---:|---:|---:|
| 0,5% | US$ 4 mi | US$ 20 mi | US$ 40 mi |
| 1% | US$ 2 mi | US$ 10 mi | US$ 20 mi |
| 2% | US$ 1 mi | US$ 5 mi | US$ 10 mi |
| 5% | US$ 400 mil | US$ 2 mi | US$ 4 mi |

Com US$ 2 mil de despesas mensais do gestor, a 20% a meta sobe de US$ 100 mil para US$ 110 mil de lucro elegível. Se cobrar só o excesso sobre uma alternativa passiva, use o **excesso** na tabela. Meses de recuperação podem pagar zero. Os exemplos são médias de escala, não renda mensal regular.

Na Meteora, ao câmbio da pergunta, 20% de performance exigiriam **~1.701 SOL/mês** de lucro do vault, ou **22,6%** dos 7.512 SOL/mês estimados para o mercado; a 10%, ~45,3%. Não é um limite físico, pois o mercado inclui perdedores, mas dimensiona a ambição. A 3% de diluição das taxas, a margem simplificada é `0,15% − 1,29% × 3% = 0,1113%`: seriam **~1,53 milhão de SOL em depósitos mensais**, cerca de 30% do fluxo informado. E nada garante que essa participação sofreria só 3% de diluição. A antiga régua de 340 SOL é insuficiente para o negócio de gestão.

**Composição não resolve o início rapidamente.** Com US$ 1.000 hipotéticos e 5% líquidos todo mês sem uma única retirada, chegar a US$ 400 mil leva cerca de 123 meses. A 2%, chegar a US$ 1 milhão leva cerca de 349 meses. Isso já presume que o retorno persista com escala. Com a banca pequena, não usaria essa alavanca como plano de negócio.

**Filtro de produto para as três portas abaixo:** o capital do depositante precisa fazer um trabalho que uma transação sem inventário não faz. O primeiro dólar pode vir de uma posição própria mínima ou de terceiros; um histórico em papel não equivale a dinheiro real. O caminho hipotético é simulação pública reproduzível → cofre pequeno de capacidade limitada, se autorizado e economicamente auditável → aumento do teto apenas quando utilização e demanda observadas justificarem. Exigir descoberta por integração pública sem aprovação discricionária e medir depósitos externos independentes, excluindo o fundador e incentivos pagos por ele. Se o único canal for venda B2B, audiência ou curadoria semanal de ativos, parar. Contrato imutável não cria distribuição.

Os limites numéricos a seguir são **escolhas de descarte**, não estimativas empíricas. Cada porta teria no máximo dois dias de trabalho local, fontes públicas gratuitas e nenhuma transação. Reconstituir meses anteriores em dois dias só é plausível com índices ou históricos já disponíveis. Se faltarem dados ou houver bloqueio, parar a rota gratuita como **inconclusiva**, sem imputar zero nem comprar dados. Não há verificação atual dos contratos, da elegibilidade regional ou da dispensa de KYC. Se o produto exigir cadastro, operação manual recorrente ou permissões incompatíveis com a jurisdição escolhida, ele sai da lista. Automação não elimina incidentes; um cofre que exige resgate manual para evitar perda não atende ao requisito.

## 3. Copy trading: a opção que ainda existe é observar a escolha entre duas ações

### O que está saturado para nós

O [Gate v5b](2026-12-21-hyperliquid-gate-v5b-report.md) não sustentou o ranking, e a [análise do teto de copy](../../wiki/teto-estrutural-copy-perps-hyperliquid.md) já propôs markout por fill, exposição spot + perp, controle de beta, replicação assimétrica, confluência e controle de adições em prejuízo. Não venderia nenhum desses como novidade. O grafo de migração D-014 terminou 0/6 e 0/2 no filtro. A reversão de choques da D-015 falhou; isso não é um teste de todos os sinais agregados. Os resultados finais de v5b/v6 ainda não estão disponíveis nesta discussão.

Na Solana, a [auditoria de capacidade](2026-12-14-capacity-audit.md) encontrou 0/60 cenários positivos. Na [D-043](2026-12-29-meteora-confirmacao-report.md), remover o 1% superior muda o sinal. Nas duas redes, o mesmo risco: **o classificador pode tornar a carteira mais confortável justamente por descartar os raros eventos que pagam as perdas**. A avaliação precisa comparar ganhos sacrificados e perdas evitadas, não só taxa de acerto.

### Porta 1 — copiar a parte voluntária de uma desmontagem de hedge

**Hipótese:** uma carteira mantém +100 unidades spot e −100 perp. Ao reduzir o hedge para −40 sem vender o spot, aceita +60 de delta. Outra carteira vende 60 spot e recompra 60 perp: o mesmo BUY de 60 no perp, mas delta final zero. Um terceiro caso é ainda mais informativo: depois de ficar neutra ou encerrar um hedge, a conta abre exposição adicional na mesma direção, pagando spread para ultrapassar o que precisava fazer. A decisão interessante é esse **excesso voluntário aparente**, não o BUY em si.

| Estado anterior: +100 spot, −100 perp | Mudança spot | Mudança perp | Delta final aproximado | Leitura |
|---|---:|---:|---:|---|
| Desmontagem proporcional | −60 | +60 | 0 | Controle mecânico |
| Redução do hedge sem vender spot | 0 | +60 | +60 | Exposição assumida, motivo desconhecido |
| Venda parcial com recompra excedente | −40 | +60 | +20 | 40 unidades explicadas pelo pareamento; 20 residuais |

**Diferença para a proposta já registrada:** somar deltas corrige a exposição da carteira. Aqui o objeto é a *transição* e seu contrafactual: comparar o mesmo fluxo perp com e sem desmontagem simultânea de inventário. É possível inclusive que a melhor informação seja o oposto: um hedge encerrado porque o funding virou caro, não porque o trader espera alta. Se o efeito desaparecer depois de controlar funding, a tese de informação morreu.

**Quem paga e por que duraria?** Se existir previsão de retorno residual, pagam as contrapartes que negociam por outros motivos ou precificam mal o movimento subsequente. Não há subsídio contratual. A possível vantagem é que a intenção econômica fica escondida quando se olha só o perp, e reposicionamentos grandes podem levar horas. A explicação rival é mais simples: alterações de colateral, saques, funding e hedge externo. Não chamaria o operador de informado até rejeitar essas alternativas. Na Solana, uma transferência para outra conta é ainda menos identificável; não gastaria uma segunda porta tentando replicar isso em memecoins.

**Economia.** Vault de US$ 5 milhões, 20% de performance, giro de entrada mensal 4× sobre a banca inteira, saídas de mesmo tamanho: US$ 20 milhões de entradas precisam render **50 bps líquidos por ciclo**. Com 39 bps de atrito de ida e volta na base da v6, exigem 89 bps brutos antes de funding; no cenário de 109 bps, 159 bps. Com teto ilustrativo de 2% do fundo por episódio, entradas de US$ 100 mil exigem pelo menos **200 episódios por mês**, e mais se o tamanho executável for menor. Se só houver 20, seriam necessários 5% líquidos por episódio nesse tamanho. A frequência provavelmente mata a ideia antes do teste de retorno.

**Porta gratuita de 1–2 dias, somente depois da leitura autorizada e com decisão própria.** Fonte candidata: arquivos já previstos no [gravador D-040](../../plans/2026-12-28-v6-gravador.md), com posições e saldos spot das 66 contas a cada ~5 min. O gravador começou depois do início da v6. Não confundir snapshots com fills; a página de teto sugere análises que os logs originais não comportam. Não usar os mesmos retornos para selecionar e validar a hipótese.

1. Antes de abrir retornos, fixar BTC, ETH e HYPE com correspondência de unidade verificada, janela comum de pelo menos 20 dias completos e somente pares spot/perp da mesma conta. Exigir hedge inicial com pernas opostas e desequilíbrio ≤10% do maior nocional por três fotos consecutivas. Calcular mudanças em unidades a preço fixo anterior, nunca por variação do valor em dólares.
2. Contar redução de pelo menos 30% do short inicial, com delta positivo adicional de pelo menos 20% da perna inicial, mantido por duas fotos. O sinal só existe na **segunda confirmação**. Controle: redução semelhante do short, delta final até 5%, pareada por ativo, regime de funding, hora e retorno prévio. Consolidar sinais do mesmo ativo em janelas de 4 h; não multiplicar capacidade por carteira. Saldos transferidos ou não reconciliáveis ficam ambíguos.
3. **PARAR para este universo e modelo de escala** se, mesmo contando todos os eventos ambíguos como elegíveis, a taxa projetada não atingir 200 episódios/mês, se menos de 10 contas contribuírem ou se uma representar mais de 25% dos eventos. Cobertura de pares de fotos abaixo de 90% ou sem controle comparável: inconclusivo. Não extrapolar de 66 contas para toda a rede.
4. Só se sobreviver: comparar retorno residual nas 4 h seguintes, entrando na foto seguinte à confirmação, contra controle e preço puro. Sem profundidade histórica, a análise só elimina: se nem a proxy a mid menos 109 bps e funding atingir 50 bps líquidos médios e superar o controle nas duas metades, parar. Se passar, ainda falta execução a US$ 100 mil, custo de hedge, robustez em dados novos e capacidade simultânea. Dias e ativos correlacionados não são observações independentes.

Isso não é uma v7 autorizada nem muda o veredito da v6. Se D-012 encerrar a família, não usaria a hipótese para contornar a decisão. D-040 dá precedência à comparação do A oficial com a correção de dupla contagem no mesmo período; se houver inversão de sinal, D-013.

## 4. Duas frentes DeFi em que o capital do vault tem função econômica

### Porta 2 — copiar liquidações pela regra do protocolo: Stability Pools da Liquity V2

**Minha primeira escolha para uma verificação de tamanho.** A conexão é entre o medo de seleção adversa na Meteora e o prêmio de liquidação. No DLMM você oferece SOL sem saber o tamanho do desconto necessário. Num fundo de estabilidade você compromete a stablecoin antes do choque e participa proporcionalmente da absorção de dívida, conforme o contrato. Não precisa ser o bot que chega primeiro.

**Mecanismo e pagador.** Na arquitetura BOLD, cada ramo tem um Stability Pool. Quando há compensação de dívida, o pool perde depósitos em BOLD e recebe colateral. O devedor liquidado abre mão de parte do patrimônio; os juros dos tomadores também podem remunerar o pool. O operador que dispara a liquidação tem remuneração própria: não somá-la ao LP. O ganho econômico é colateral vendável menos BOLD consumido, custos e variação cambial, mais juros realmente recebidos. Não marcar o desconto nominal do oráculo como lucro.

**O diferencial que eu testaria:** o produto padrão é acessível diretamente. Um vault só merece existir se puder alocar entre ramos com o mesmo ativo de depósito melhor que uma cesta passiva **depois da própria diluição**. Fixar uma regra: em cada semana alocar proporcionalmente aos juros efetivamente destinados a cada pool nos 28 dias anteriores, corrigidos pela profundidade já depositada. Para receitas esperadas `Jᵢ`, depósitos externos `Sᵢ` e aporte `xᵢ`, maximizar `Σ Jᵢ xᵢ/(Sᵢ+xᵢ)` sob caixa e limites. O dólar marginal vale `Jᵢ Sᵢ/(Sᵢ+xᵢ)²`. Isso penaliza a entrada em pool pequeno que anuncia APR enorme, mas não absorve capital. **Não prever crises pelo gargalo de TVL**: perdas de liquidação entram no resultado e no estresse, não como prêmio certo no ranking.

**Capital e sobrevivência.** Exemplo: US$ 10 milhões externos, 20% de performance sobre excesso contra a cesta direta. O motor precisa gerar **US$ 100 mil/mês a mais que a cesta**, 1% mensal adicional. Se só conseguir 0,2%, o TVL necessário vira US$ 50 milhões, o que piora a diluição. Com participação máxima de 10% em cada pool após entrada, US$ 10 milhões integralmente empregados exigem pelo menos US$ 90 milhões externos nos ramos acessíveis. Se a margem de liquidação líquida for 2% e não houver vantagem de juros, precisa absorver US$ 5 milhões de dívida/mês, correspondente a US$ 50 milhões/mês no sistema com 10% de participação, **antes de descontar o que a cesta já ganha**. São condições, não volumes observados. Um choque negativo de 10% sobre sete vezes o volume de um mês normal elimina 35 meses de prêmio de 2% sobre volume normal, ignorando juros.

**Onde morre.** O depositante pode acessar a estratégia passiva sem pagar o gestor. A diferença entre ramos pode ser pequena, arbitrada ou compensar risco de descolamento de LST, BOLD, oráculo e restrições de saque. A correlação sobe justamente nas liquidações. Um vault que conta com resgate instantâneo piora o problema. Flashloan não compra a participação histórica do pool. A hipótese difere de D-034 (proteger o devedor), D-033 (comprar desconto da fila) e D-049 (votar emissões), mas herda a lição da Aero: **o adversário é a alternativa gratuita já existente**.

**Porta gratuita de 1–2 dias.** Fontes para eventual conferência: [Liquity Bold](https://github.com/liquity/bold), contratos Ethereum `CollateralRegistry`, `StabilityPool`, `TroveManager`, `ActivePool`, versões implantadas, logs de compensação e distribuição de juros, `getTotalBoldDeposits()`, transferências BOLD e colateral. Conferir ABIs e endereços oficiais antes de contar fluxos. Usar logs públicos `eth_getLogs`, blocos e, se disponível gratuitamente, `eth_call` histórico. Preços de venda pelos swaps e estados dos pools BOLD/stable e colateral/ETH identificados previamente. Sem história gratuita suficiente, parar por dados.

1. Congelar os últimos 180 dias UTC completos e todos os ramos oficiais existentes em cada data, inclusive os que fecharam. Em cada mês calcular juros distribuídos e, para cada compensação, o excedente positivo do colateral ao oráculo sobre dívida extinta. Separar emissões temporárias. Não contar devolução do principal nem TVL como receita.
2. **Primeiro descarte, sem otimizar alocação:** calcular 10% desse bolo bruto otimista, sem perdas, custo ou remuneração do benchmark. Para um mandato cujo retorno vem desses fluxos, se a média mensal ficar abaixo de US$ 100 mil ou depender de um único mês para atingir o alvo, **PARAR**. É teto condicional ao oráculo e à participação escolhida, não limite de toda operação direcional em ETH.
3. Se sobreviver, comparar a regra semanal contra pesos proporcionais aos depósitos externos, mesmo capital e data. Teto de 10% pós-aporte por ramo, caixa ocioso incluído, saída do colateral após 30 min a preço realizável, gás, troca de BOLD e perdas nas compensações. **PARAR** se o excesso mensal médio ficar abaixo de US$ 100 mil a US$ 10 milhões ou não for positivo nas duas metades. Menos de 95% dos fluxos por valor reconciliados: inconclusivo. O objetivo de dois dias é sobretudo o primeiro descarte.

### Porta 3 — comprar lotes recorrentes que o próprio protocolo precisa vender

**Exemplo para procurar: leilões de recompensas de estratégias Yearn V3 que usem a infraestrutura de leilão da Yearn.** Não assumir que toda estratégia a usa, nem que há volume suficiente. A oportunidade nasce de uma tarefa delegada pelo protocolo: converter recompensas acumuladas em ativo-base. Não exige convencer LPs a instalar um firewall, nem captar ordens de varejo.

**Mecanismo e pagador.** Um vault produtor recebe um token de incentivo e precisa vendê-lo. Se a estratégia delega essa conversão a um leilão público, aceita um preço em troca da execução. O comprador recebe o desconto econômico após a saída. Pagam os beneficiários da estratégia vendedora pelo serviço de conversão; a emissão já recebida não é lucro adicional do comprador. O único motivo para sobrar margem por minutos seria uma restrição real de balanço: lotes maiores que a profundidade imediata, mas pequenos em relação ao fluxo de compra distribuído ao longo das horas seguintes.

**A conexão com Jupiter:** lá eu queria criar profundidade para atrair uma venda desconhecida. Aqui observo primeiro uma intenção de venda economicamente identificável, de tamanho conhecido, e decido quanto desconto exijo para absorvê-la. A emissão pode causar venda persistente: origem conhecida não significa fluxo benigno.

**Separar dois negócios.** Se o lote pode ser comprado, convertido e o empréstimo devolvido atomicamente, o preço tende a cruzar a fronteira de arbitragem e atrair bots na mesma janela. Para caixa próprio: 10 bps líquidos exigem US$ 20 milhões/mês efetivamente ganhos em leilões; a 2 bps, US$ 100 milhões. É preciso pagar gás de falhas, prioridade e eventual prêmio do empréstimo. Sem inventário, não há justificativa óbvia para pedir TVL. O vault só tem função no segundo negócio: comprar **antes de a saída imediata ser rentável** e sair parceladamente, tomando risco de preço por horas. Não é desconto de fila de resgate: não há promessa de paridade ao final.

**Economia do vault.** A 20% de performance e 50 bps líquidos por lote, precisa comprar e revender **US$ 20 milhões/mês**. Com participação de 10% do fluxo elegível, é preciso mercado de US$ 200 milhões/mês. Se o ciclo completo levar 6 h e a utilização média for 25%, o capital médio necessário seria `20 mi × 6/(720 × 0,25) ≈ US$ 667 mil` de terceiros. Com 24 h e 10% de utilização sobe a US$ 6,67 milhões. Picos simultâneos podem exigir mais. Uma perda de 10% sobre um lote consome o ganho de **20 lotes** de tamanho igual a +0,5%; binariamente, seriam necessários mais de 95,2% de lotes bons para empatar nessa distribuição ilustrativa. Não é estimativa de acerto.

**Onde morre.** Meu palpite é falta de volume, antes mesmo da competição. Outros riscos: leilão com comprador privilegiado, incentivo ilíquido, lotes correlacionados com desbloqueios, taxa de transferência, concorrência de balcão ou necessidade de auditar uma fazenda diferente toda semana. Restringiria o universo a uma única família de contratos e ativos fungíveis previamente admitidos por critérios determinísticos. Se exigir exceções manuais, descartar.

**Porta gratuita de 1–2 dias.** Ponto de partida: [Yearn — organização de código](https://github.com/yearn), implementações `Auction` e `AuctionFactory` e respectivos registros oficiais de implantação. Identificar na ABI os eventos de criação, início e tomada de lote; cruzar com `Transfer` dos dois ERC-20 e recibos para obter quantidades realmente liquidadas. Não assumir nome de evento nem confundir lote anunciado e vendido. Ambiente inicial: Ethereum, últimos 90 dias UTC completos, leilões públicos com pagamento em stablecoin ou WETH, sem ampliar redes depois do resultado.

1. **Dia 1:** identificar lotes, preço inicial, função de decaimento, horários, quantidades, comprador e tempo até a primeira execução. Excluir intervalos exclusivos. Parar se não houver registro público gratuito que permita reconstruir ≥90% do valor liquidado no universo definido ou se não for possível delimitar o universo. O veredito nesse caso é de cobertura.
2. **Teste de tamanho:** contar apenas lotes que ficaram acessíveis por ≥60 s antes de serem tomados. A 10% de captura, se o volume médio mensal for inferior a US$ 200 milhões, **PARAR o modelo de 50 bps**. Para não confundir escolha de margem com limite físico, reportar também o desconto líquido necessário `100.000/(0,10 × volume mensal)`. Se nem todo o desconto positivo observado para os vencedores, atribuído a nós na proporção definida, alcançar o alvo, descartar também essa fonte de prêmio.
3. **Dia 2, se couber:** fixar a primeira oportunidade com desconto de 1% sobre uma referência externa líquida e exigir que o lote permaneça disponível por mais 60 s. Recalcular preço, saldo remanescente e saída imediata; separar arbitragem instantânea de absorção de inventário. Para a segunda, simular seis vendas horárias iguais contra profundidade independente, limitadas a 1% do volume de terceiros por hora. Não usar o próprio lote como volume de saída. Marcar sobra a preço executável conservador e reportar falhas. **PARAR** se o líquido médio ponderado ficar abaixo de 50 bps, se uma das metades perder ou se retirar o maior token derrubar o resultado a zero. Sem histórico de profundidade, não declarar margem executável.

## 5. Crítica às duas ideias sugeridas por outra mente

### Liquidar colateral exótico com flashloan

**O relógio começa quando o negócio fica lucrativo, não quando a conta fica liquidável.** Um leilão aberto há 45 minutos pode ter ficado rentável há apenas um bloco. Medir a idade da dívida superestima a janela disponível para um operador lento.

- **Euler V2:** desconto associado à saúde da conta não é necessariamente uma curva de preço em função do tempo. A liquidação pode transferir passivo e colateral ao liquidante; é preciso demonstrar fechamento de todo o ciclo na versão escolhida.
- **Morpho Blue:** o incentivo de liquidação associado ao LLTV não é por padrão um leilão holandês temporal. Um callback pode viabilizar liquidação sem pré-financiar todo o principal, mas não cria comprador para o colateral.
- **LlamaLend:** a conversão gradual no LLAMMA é distinta da liquidação final; não contar todo movimento de bandas como bônus disponível a terceiros.
- **HyperEVM:** é o ambiente de execução. A existência de um empréstimo flash ali não garante atomicidade com uma ordem no HyperCore. Exigiria prova de que as pernas relevantes terminam na mesma transação e no mesmo domínio.

Essas distinções arquiteturais precisam ser conferidas por contrato e versão antes de qualquer teste futuro. A [D-038](2026-12-24-mev-etapa2-blocos-report.md) já encontrou arbitragens minúsculas em uma janela curta; zero liquidações nessa janela não mede o universo de crédito em crise. D-035 encerrou proteção do devedor, outra função econômica.

**Conta eliminatória:** a 1% líquido por dívida efetivamente liquidada, US$ 2 milhões/mês de vitórias para o operador; a 5% de participação, US$ 40 milhões/mês de dívida elegível. Via vault a 20% de performance, US$ 200 milhões/mês no mercado sob as mesmas premissas. A diferença entre preço de oráculo e revenda do colateral exótico pode consumir o desconto inteiro. Se a revenda leva horas, o empréstimo flash deixa de resolver. Por isso prefiro testar primeiro o comprador pré-comprometido da Porta 2. **Não abriria uma quarta porta para um liquidante genérico.**

### Solver de intents de cauda longa e wrappers

Existe uma ideia legítima: um token que o roteador trata como ilíquido pode ser conversível pelo próprio contrato em um ativo líquido. Mas `convertToAssets` não é prova de `redeem` disponível, ativo realizável, limite suficiente ou preço líquido. A [D-033](../../wiki/desagio-fila-resgate.md) já mostra por que o valor contábil pode enganar.

Há três competições diferentes: poder ver a ordem, ter permissão de liquidá-la e vencer economicamente. CoW pode exigir integração, admissão e garantias do solver; no UniswapX é preciso separar exclusividade e janela pública; Fusion pode exigir condições de acesso ao conjunto de resolvers. Não afirmo as condições atuais sem verificação. Se houver KYC, parceiro obrigatório, capital bloqueado incompatível ou dependência de uma negociação recorrente, descartar aquela via.

**Conta eliminatória:** a 5 bps líquidos residuais depois de devolver melhoria de preço ao usuário e pagar execução, são US$ 40 milhões/mês preenchidos pelo próprio operador. A 5% de participação são US$ 800 milhões/mês de fluxo **dessas ordens elegíveis**, não do agregador inteiro. Como vault com 20% de performance, a exigência quintuplica. Se a conversão é pública e atômica, por que o roteador não a incorporaria? Se não é, voltamos ao risco de inventário. Não é minha escolha para um vault sem distribuição própria.

## 6. O que eu decidiria hoje

| Ordem | Pergunta que vale responder primeiro | Principal motivo para desistir |
|---|---|---|
| 1 | Liquity V2: há prêmio suficiente **acima do que o depositante já consegue sozinho**? | Juros e descontos vão para uma alternativa passiva já acessível. |
| 2 | Copy de transição de hedge: há decisões voluntárias suficientes para absorver capital? | Poucos episódios e hedge externo invisível. Só discutir após D-040 e conforme D-012. |
| 3 | Leilões de recompensas: existe volume lento que exige capital por horas? | A cauda lenta provavelmente é pequena ou tóxica. |

**A pergunta de projeto que eu inverteria:** se amanhã o contrato receber US$ 5 milhões, a oportunidade aumenta, continua igual ou desaparece? No copy, cresce o impacto. No Stability Pool, cai a receita por dólar. Nos leilões, o ganho deixa de crescer quando todos os lotes elegíveis já cabem no caixa. Nos três casos, a capacidade precede o APR. A [D-036/D-039](2026-12-24-polymarket-maker-porta-report.md) já deu um exemplo de uma remuneração grande no agregado que não sustentou o risco no tamanho desejado.

Para um vault imutável, eu exigiria uma razão verificável para terceiros delegarem: acesso econômico a lotes indivisíveis, redução mensurável do custo por depositante ou retorno incremental contra o protocolo aberto. A automação teria de operar com permissões estreitas, contabilizar perdas antes de emitir ou resgatar cotas, interromper novas exposições com dado vencido e permitir saída sem depender da boa vontade do gestor. Isso restringe o universo; não substitui demanda, segurança, auditoria ou validação jurídica. A [estratégia de negócio](../../wiki/estrategia-negocio-cascata-escolhas.md) é uma hipótese comercial, não evidência de captação.

Eu também retiro o LP Risk Firewall como prioridade para este fundador: monetizar perda evitada exige distribuição e um contrafactual difícil de cobrar, justamente o desalinhamento de D-028/D-035. E não migraria para outra chain pelo simples argumento de haver menos bots. Menos concorrência pode significar menos renda a disputar.

**Minha convicção final:** existe uma diferença entre “há carteiras com informação” e “há capacidade para monetizá-las como gestor”. A primeira pode ser verdadeira mesmo quando a segunda é falsa. Eu preservaria essa hipótese intelectual, respeitaria D-048 e daria prioridade às leituras já marcadas de janeiro. Nenhuma das portas acima justifica hoje comprometer capital, desenvolver um contrato ou alterar a D-050.
