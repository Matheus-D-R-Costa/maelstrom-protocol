# Minha quarta visão independente sobre a Meteora DLMM

<!-- Fonte: resposta integral do assistente ao fundador em 2026-12-30. -->

Vou começar pela conclusão, porque não quero que você precise ler toda a análise para descobrir se eu concordo com as outras três mentes.

**Eu concordo com o encerramento da linha de pesquisa que vocês executaram. Mas não estou convencido de que a oportunidade econômica esteja esgotada.**

Existe uma diferença importante entre essas duas afirmações.

Acredito que vocês investigaram extensivamente **como fornecer liquidez**, mas investigaram relativamente pouco **por que determinada liquidez é economicamente valiosa naquele instante, quem gera a demanda por ela e quem está prestes a consumir essa liquidez de maneira tóxica**.

Essa diferença muda completamente as hipóteses que eu investigaria.

Depois de conferir os relatórios, tenho três ideias que considero genuinamente diferentes das anteriores. Uma delas, em particular, eu considero suficientemente interessante para merecer uma última discussão antes de enterrar definitivamente a questão intelectual.

Não estou sugerindo desfazer D-048. A análise abaixo é uma revisão independente da tese, não uma reabertura operacional.

---

## 1. Resolvendo o paradoxo dos vencedores

### Minha hipótese: vocês estão procurando habilidade de execução onde pode existir habilidade de alocação de risco

Vamos organizar a evidência.

| Característica | Vencedoras | Perdedoras |
|---|---:|---:|
| Profundidade da faixa | 51% | 51% |
| Reabertura em até 5 minutos | 59% | 52% |
| Espera mediana | 14 s | 19 s |
| Recentragem após subida | 70% | 69% |
| Recentragem após queda | 19% | 20% |
| Saída relativa ao piso | 0,99 | 0,99 |
| Eficiência de taxas por hora | Sem vantagem demonstrada | Sem vantagem demonstrada |
| Resultado futuro | Positivo no agregado observado | Negativo no agregado observado |

Minha interpretação é que **as vencedoras e perdedoras podem estar utilizando praticamente o mesmo software, mas alimentando-o com decisões de alocação diferentes**.

Imagine dois operadores utilizando exatamente o mesmo robô de LP:

- Mesmo algoritmo de distribuição de bins.
- Mesma lógica de recentragem.
- Mesmo intervalo de execução.
- Mesmo procedimento de saída.
- Mesma infraestrutura.

Porém:

- O operador A expõe capital a 100 oportunidades, evitando parte dos eventos de deterioração estrutural.
- O operador B expõe capital a 100 oportunidades, incluindo vários desses eventos.

Quando ambos aparecem na mesma moeda, no mesmo dia, em condições semelhantes, apresentam resultados semelhantes.

Quando agregamos os portfólios, apresentam resultados radicalmente diferentes.

Isso não é um paradoxo matemático. É um problema de observação condicional.

### A decomposição que está faltando

A rentabilidade de uma carteira pode ser decomposta, simplificadamente, como:

$$
R_i = \sum_s w_{i,s}\cdot r_{i,s}
$$

Onde:

- $s$ representa um estado de mercado;
- $w_{i,s}$ é a participação dos depósitos da carteira naquele estado;
- $r_{i,s}$ é o resultado da carteira naquele estado.

A diferença entre vencedoras e perdedoras pode vir de duas fontes:

$$
\underbrace{\sum_s (w_{V,s}-w_{P,s})r_{P,s}}_{\text{Escolha e alocação}}
+
\underbrace{\sum_s w_{V,s}(r_{V,s}-r_{P,s})}_{\text{Execução dentro do estado}}
$$

Essa decomposição exige suporte comum ou tratamento explícito dos estados sem comparação.

Vocês investigaram boa parte do segundo termo.

**O primeiro continua parcialmente desconhecido.**

E existe evidência disso nos próprios relatórios.

Na [D-044 — Persistência](2026-12-30-meteora-persistencia-report.md), a diferença observada entre vencedoras e perdedoras muda da seguinte maneira:

| Comparação | Dezembro | Novembro |
|---|---:|---:|
| Antes de controlar moeda e dia, no subconjunto pareável | +0,42 p.p. | +0,89 p.p. |
| Mesma moeda e mesmo dia | +0,20 p.p. | +0,44 p.p. |

A diferença cai aproximadamente pela metade. O restante tem intervalo que inclui zero.

Isso aponta para uma explicação plausível, mas ainda não identifica causalmente a origem do ganho.

#### E tem uma peça ainda mais interessante

**Mesma moeda e mesmo dia não significa mesmo estado econômico.**

Uma memecoin pode apresentar, durante um único dia:

- Liquidez profunda e distribuída.
- Entrada de compradores orgânicos.
- Distribuição coordenada de grandes holders.
- Migração de volume entre DEXs.
- Retirada de liquidez relevante.
- Colapso quase completo.

Tudo isso pode acontecer sem mudar o endereço da moeda ou a data.

Comparar dois LPs pela moeda e pelo dia é quase como comparar dois motoristas dizendo que ambos passaram pela mesma estrada na mesma terça-feira. Um pode ter passado antes do deslizamento e o outro durante.

---

## 2. Uma ressalva que muda bastante minha confiança na persistência

Encontrei uma informação nos relatórios que eu considero tão importante quanto os intervalos positivos apresentados na pergunta.

Na conferência posterior da D-044:

> Sem as cinco melhores ganhadoras e as cinco piores perdedoras, a diferença de dezembro desaparece e fica em −0,05%.

Além disso, o intervalo das próprias ganhadoras de dezembro foi de **−0,05% a +0,49%**, apesar da diferença positiva contra as perdedoras.

E na [D-043 — Confirmação](2026-12-29-meteora-confirmacao-report.md):

| Remoção | Resultado líquido de dezembro |
|---|---:|
| Nenhuma | +0,39% |
| Melhor carteira | +0,27% |
| Cinco melhores carteiras | +0,17% |
| Dez melhores carteiras | +0,10% |
| Vinte melhores carteiras | +0,04% |
| 1% das posições mais lucrativas | **−0,10%** |

Isso me leva a uma interpretação diferente:

**Talvez exista mais persistência na capacidade de perder dinheiro do que na capacidade de ganhar dinheiro.**

Essa distinção é enorme.

Se for verdadeira, o algoritmo ideal não precisa descobrir quem são os gênios da Meteora. Ele precisa descobrir **quais riscos aparentemente remunerados possuem expectativa negativa**.

Também há uma correção importante na leitura do cemitério: a tabela da D-044 apresenta −0,07% para a divisão decisiva e, separadamente, +0,25% no cenário agregado sem atraso e sem diluição, que cai a −0,09% sem as cinco melhores. Portanto, não trataria −0,07% como resultado universal da cópia perfeita.

O veredito continua desfavorável à cópia.

---

## 3. Antes das ideias: a barreira matemática dos US$ 20 mil

Usando o cenário fornecido de SOL a US$ 58,79:

$$
US\$20.000 \div 58,79 = 340,19\ SOL/mês
$$

### Quanto do mercado precisamos capturar?

| Grandeza | Mercado mensal | Participação necessária |
|---|---:|---:|
| Taxas brutas | 65.877 SOL | 0,52% |
| Lucro líquido agregado | 7.512 SOL | 4,53% |
| Lucro das vencedoras | 13.618 SOL | 2,50% |
| Perdas das perdedoras | 6.106 SOL | 5,57% |

A diferença entre capturar **0,52% das taxas** e **4,53% do lucro líquido** é o que torna essa pesquisa interessante.

Estamos diante de um mercado em que aproximadamente grande parte da receita bruta é consumida pela própria atividade econômica de fornecer liquidez.

### O problema da diluição

Usando os números agregados de outubro e novembro:

- Taxas: +1,29%.
- Perda de preço: −1,03%.
- Rede: −0,06%.
- Venda: −0,05%.
- Líquido: +0,15%.

Se fizermos uma aproximação em que a diluição reduz somente as taxas recebidas, mantendo os demais componentes constantes:

$$
R(d)=0,15\%-1,29\%\times d
$$

| Diluição das taxas | Líquido por SOL depositado | Depósitos necessários por mês para US$ 20 mil |
|---:|---:|---:|
| 0% | +0,150% | 226.796 SOL |
| 3% | +0,111% | 306.481 SOL |
| 5% | +0,0855% | 397.889 SOL |
| 9,1% | +0,0326% | ~1.043.000 SOL |
| 11,63% | ~0% | Economicamente inviável |

Isso é uma sensibilidade simplificada, não uma simulação da DLMM: adicionar liquidez também altera execução, inventário, fluxo roteado e perda de preço.

Mas evidencia o problema.

#### Depósito mensal não é capital parado

Se conseguíssemos girar integralmente o capital dez vezes por dia, durante 30 dias, esses números virariam:

| Diluição | Capital necessário, com 300 giros/mês |
|---:|---:|
| 0% | ~US$ 44 mil |
| 3% | ~US$ 60 mil |
| 5% | ~US$ 78 mil |
| 9,1% | ~US$ 204 mil |

Parece atraente, mas **300 giros mensais integralmente investidos são uma hipótese extremamente exigente**. Dependem da disponibilidade simultânea de oportunidades, duração de posições, tempo ocioso, bloqueio de capital e liquidez por bin.

O verdadeiro gargalo pode não ser quantidade de dinheiro.

Pode ser **quantas oportunidades lucrativas conseguem absorver esse dinheiro sem destruir a própria margem**.

---

## 4. Ideia nº 1 — Liquidez como geradora de demanda: capturar rotas da Jupiter

**Minha favorita entre as hipóteses de operação própria.**

Essa ideia começa questionando uma premissa implícita dos experimentos anteriores:

> E se o volume negociado em um pool não for uma variável independente da nossa liquidez?

### O mecanismo econômico

Quando analisamos diluição, normalmente pensamos:

```text
Pool recebe determinado volume
             ↓
Adicionamos liquidez
             ↓
Dividimos as mesmas taxas com mais LPs
```

Mas em um ecossistema de agregadores existe outra possibilidade:

```text
Adicionamos liquidez economicamente relevante
                    ↓
Melhoramos a cotação executável do pool
                    ↓
O agregador passa a selecionar esse pool
                    ↓
Volume anteriormente enviado a outra DEX migra
                    ↓
O pool passa a gerar novas taxas
```

Ou seja, nossa liquidez poderia **criar demanda para aquele pool**, capturando fluxo que antes não passava por ele.

Não se trata de prever qual token vai subir, nem de entrar depois de observar taxas elevadas.

Trata-se de encontrar mercados nos quais uma quantidade relativamente pequena de liquidez muda a competitividade de uma rota.

#### Exemplo hipotético

Uma venda de 10 SOL equivalentes em determinada memecoin possui as seguintes alternativas:

| Mercado | SOL recebido pelo usuário |
|---|---:|
| Raydium | 9,76 |
| Meteora antes da nossa liquidez | 9,72 |
| Meteora depois da nossa liquidez | 9,81 |

Antes, a Meteora perdia aquela oportunidade de execução. Depois, pode passar a receber parte ou todo o fluxo, dependendo da divisão de rotas, taxas e demais restrições do agregador.

A variável interessante não é a vacância sozinha.

É a **elasticidade do volume roteado em relação à liquidez marginal adicionada**.

### A matemática econômica

Se $L$ é a liquidez concorrente efetiva e $q$ é a nossa liquidez:

$$
F(q)=\frac{q}{L+q}\times V(q)\times f
$$

Onde:

- $V(q)$ é o volume que chega ao pool depois da nossa entrada;
- $f$ é a taxa efetivamente destinada aos LPs.

Numa aproximação local, se adicionarmos 10% da liquidez existente, precisamos aumentar o volume correspondente em 10% para neutralizar a diluição por unidade de capital.

| Aumento de liquidez | Aumento de volume | Receita de taxas por unidade de liquidez |
|---:|---:|---:|
| +10% | 0% | −9,1% |
| +10% | +5% | −4,5% |
| +10% | +10% | 0% |
| +10% | +30% | **+18,2%** |
| +10% | +100% | **+81,8%** |

**A diluição pode ser compensada pela geração de volume marginal.**

Isso precisa ser medido bin a bin e por direção de negociação. Uma posição distribuída por dezenas de bins não tem necessariamente essa mesma participação em cada execução.

### Quem está pagando?

- Traders dispostos a pagar pela execução.
- LPs de outras DEXs que deixam de capturar esse fluxo.
- Eventualmente, arbitradores que utilizam a nova profundidade disponível.

Não existe dinheiro gratuito: podemos capturar taxas enquanto absorvemos inventário que se desvaloriza.

### Por que os bots ainda não drenaram isso?

Não sei se não drenaram. Essa é uma hipótese que precisa sobreviver ao teste.

A possível barreira competitiva seria que essa estratégia exige:

- Reconstrução simultânea de múltiplas DEXs.
- Simulação contrafactual da cotação com a nossa própria liquidez.
- Conhecimento da distribuição de tamanhos das ordens.
- Identificação de rotas competitivas por direção.
- Capacidade de distinguir volume incremental saudável de volume tóxico.

É um problema mais difícil que classificar pools por taxa/TVL.

### Conta até US$ 20 mil/mês

Cenário puramente hipotético:

| Parâmetro | Valor |
|---|---:|
| Capital próprio | US$ 100.000 |
| Giro mensal integral equivalente | 100× |
| Depósitos mensais equivalentes | US$ 10 milhões |
| Retorno líquido necessário por depósito | **0,20%** |
| Receita líquida mensal | **US$ 20.000** |

Para ilustrar o mecanismo, suponha:

- Taxas originais: 1,29%.
- Aumento do volume roteado: 30%.
- Liquidez adicionada: 10%.
- Demais perdas e custos permanecem em 1,14%.

$$
1,29\%\times\frac{1,30}{1,10}-1,14\%
=0,3845\%
$$

A margem seria suficiente nesse cenário.

Porém, se a perda de preço aumentar somente mais 0,20 ponto percentual, o retorno cairia para aproximadamente **0,1845%**, abaixo da meta com esse giro.

A D-048 já sugere que isso é um perigo real.

### Onde provavelmente morre

**A liquidez nova melhora a rota justamente para o fluxo que mais nos prejudica.**

Imagine que a moeda começou a desabar e outros LPs retiraram suas ofertas de compra. Nós detectamos uma oportunidade de capturar a rota, disponibilizamos SOL e nos transformamos na melhor saída disponível para quem quer se desfazer do ativo.

Ganhamos a competição pelas taxas e perdemos a competição econômica.

Outra possibilidade é que as janelas de vantagem de roteamento durem poucos segundos. Nesse caso, a estratégia viola sua restrição de não depender de velocidade extrema.

### Kill-fast gratuito — 1 a 2 dias

**Dados públicos necessários:**

- [SDK oficial Meteora DLMM](https://github.com/MeteoraAg/dlmm-sdk) para reconstrução dos bins.
- [Documentação Jupiter](https://dev.jup.ag/) e cotações públicas disponíveis, verificando condições de acesso.
- RPC público Solana, `getMultipleAccounts`, para estados dos pools.
- Estados dos pools concorrentes Raydium/PumpSwap dos mesmos tokens.
- Swaps públicos observados para estimar a distribuição dos tamanhos.

**Desenho:**

1. Congelar previamente uma amostra de 30 pares com liquidez concorrente.
2. Observar estados em intervalos compatíveis com infraestrutura gratuita.
3. Simular localmente nossa adição de liquidez, sem enviar transações.
4. Comparar as cotações antes/depois para vendas equivalentes a 1, 5, 10 e 25 SOL.
5. Identificar oportunidades que persistam por pelo menos 60 segundos.
6. Estimar o teto de taxas incrementais, incluindo participação efetiva nos bins atravessados.

**Critério proposto de PARAR, antes dos resultados:**

- Impossibilidade de reconstruir a cotação contrafactual com fidelidade no orçamento gratuito; ou
- Menos de 10 mercados com mudança persistente de competitividade; ou
- Mesmo atribuindo otimisticamente todo o fluxo elegível novo à nossa rota, o teto mensal de contribuição incremental ficar abaixo de 340,2 SOL, caso a tese dependa exclusivamente dessa contribuição.

A última condição é um filtro econômico otimista para a hipótese incremental, não uma prova de inviabilidade de todo LP.

**Se sobreviver, ainda precisaríamos medir a seleção adversa.**

---

## 5. Ideia nº 2 — Vender proteção contra fluxo tóxico em vez de fornecer liquidez

Essa é a que considero mais interessante **como mecanismo DeFi e negócio**, embora tenha uma dificuldade comercial importante.

Vocês estão tentando entrar em um mercado que perde aproximadamente **6.106 SOL por mês somente entre as carteiras perdedoras**, segundo sua extrapolação.

E se, em vez de disputar os 7.512 SOL de lucro líquido, disputássemos uma fração das perdas evitáveis?

### O mecanismo: um LP Risk Firewall

Imagine um vault não custodial dedicado a gestores de LP existentes, com uma política adicional de controle de risco.

O operador continua responsável por escolher:

- Moedas.
- Pools.
- Bins.
- Recentragem.
- Estratégia de LP.

O mecanismo acrescenta uma função:

> Impedir ou reduzir exposição quando a capacidade de os vendedores despejarem tokens exceder materialmente a capacidade do mercado de absorvê-los.

Não é simplesmente filtrar Top 10 holders.

A ideia é medir **passivos potenciais de venda contra liquidez executável**, como se estivéssemos analisando o balanço de uma instituição financeira.

#### A variável que eu construiria

$$
\text{Overhang} =
\frac{\text{Valor executável de inventário potencialmente vendedor}}
{\text{Profundidade compradora independente disponível}}
$$

A parte difícil está no numerador e no denominador.

O numerador pode considerar:

- Tokens recém-transferidos de carteiras concentradas.
- Inventário de clusters de aquisição muito barata.
- Tokens que saíram de mecanismos de restrição ou vesting observáveis.
- Aumento recente da quantidade economicamente disponível para venda.

O denominador deve considerar:

- SOL que pode absorver vendas dentro de uma queda de preço predefinida.
- Profundidade compartilhada entre rotas.
- Liquidez retirada ou cuja permanência não é garantida.
- Exclusão da nossa própria liquidez.

#### Exemplo

| Característica | Token A | Token B |
|---|---:|---:|
| Volume em 1h | US$ 2 milhões | US$ 2 milhões |
| Taxas da pool | 2% | 2% |
| Concentração Top 10 | 28% | 28% |
| Inventário potencialmente vendedor, avaliado pelo preço de referência | US$ 50 mil | US$ 800 mil |
| Profundidade de compra independente até −20% | US$ 300 mil | US$ 80 mil |
| Razão de pressão potencial | 0,17× | **10×** |

O último exemplo usa inventário marcado a preço de referência como aproximação do numerador, não receita executável de liquidação.

Esses dois tokens podem parecer semelhantes para os filtros da D-045, mas representam riscos estruturalmente diferentes para quem está oferecendo SOL.

### A conexão não óbvia com o Maelstrom original

O antigo [Funding Graph](../../wiki/funding-graph.md) tentava identificar quem estava acumulando para antecipar uma valorização.

Aqui eu inverteria sua finalidade:

**Usaria o grafo para descobrir quem tem capacidade econômica de destruir o nosso LP.**

Não precisamos provar que duas carteiras pertencem ao mesmo dono. Precisamos descobrir se existe concentração suficiente de oferta potencial para tornar o risco incompatível com a remuneração recebida.

### Quem está pagando?

Nesse modelo, o pagador é o próprio LP que deseja uma política de proteção melhor.

A fonte de valor econômico seria a redução de perdas evitáveis. A remuneração poderia ser:

- Uma pequena taxa sobre capital protegido.
- Uma taxa sobre atividade protegida.
- Uma participação no resultado líquido positivo do vault.

Eu evitaria cobrar diretamente sobre “perda evitada” sem um contrafactual auditável: é muito fácil inventar economias que o usuário nunca teria sofrido.

### Por que os bots ainda não drenaram isso?

Há uma possível assimetria entre quem é excelente em:

- distribuir liquidez;
- automatizar posições;
- executar transações;

e quem consegue reconstruir inventário econômico, vínculos e liquidez independente entre vários protocolos.

Mas não presumiria que os melhores operadores estejam desprotegidos. Eles podem já utilizar informações privadas ou sistemas equivalentes.

### Conta até US$ 20 mil/mês

O universo das perdedoras representa aproximadamente:

$$
6.106\times58,79 = US\$358.972/mês
$$

Se o mecanismo conseguisse evitar 30% dessas perdas **líquidas dos ganhos sacrificados**:

$$
US\$358.972\times30\%=US\$107.692
$$

Uma captura econômica de 20% dessa melhoria produziria:

$$
US\$107.692\times20\%=US\$21.538/mês
$$

Mas isso exige adoção praticamente integral naquele universo.

| Adoção do universo de perdas | Perda evitada | Captura econômica | Receita mensal hipotética |
|---:|---:|---:|---:|
| 10% | 30% | 20% | US$ 2.154 |
| 25% | 30% | 20% | US$ 5.385 |
| 50% | 30% | 20% | US$ 10.769 |
| 100% | 30% | 20% | US$ 21.538 |

Aqui aparece o problema comercial.

Uma alternativa seria uma cobrança por depósito processado:

| Taxa cobrada | Volume mensal necessário |
|---:|---:|
| 1 bp | US$ 200 milhões |
| 3 bps | US$ 66,7 milhões |
| 5 bps | US$ 40 milhões |
| 10 bps | US$ 20 milhões |

A 5 bps, precisaríamos processar cerca de **13,3% dos depósitos mensais estimados**.

O capital próprio de negociação poderia ser próximo de zero, além do capital operacional, desenvolvimento e auditoria. A diluição direta dos bins seria zero se apenas protegêssemos posições que já seriam abertas pelos clientes, embora as decisões de bloqueio mudassem o mercado.

### Onde provavelmente morre

Em dois lugares:

1. **As perdas podem não ser previsíveis antes do evento.**
2. **Distribuição comercial.** Um contrato imutável não produz usuários automaticamente.

O segundo é especialmente importante para você: não depender de audiência e não realizar trabalho manual recorrente torna esse modelo difícil. Precisaria existir adoção programática por outros protocolos ou uma demanda orgânica demonstrável pelo vault.

### Kill-fast gratuito — 1 a 2 dias

Eu faria primeiro um teste ainda mais barato do que reconstruir todos os holders.

#### Etapa A — O oráculo perfeito teria tamanho?

Utilizar os dados já existentes da D-042 e D-043.

Simular um mecanismo hipotético que consegue, retrospectivamente, bloquear apenas um subconjunto das posições que geraram grandes perdas.

Isso não seria um backtest de estratégia. Seria um cálculo do **limite superior econômico** do produto.

- Qual a perda agregada das posições com resultado inferior a −10%?
- Quanto está concentrado em episódios independentes?
- Quanto sobra se o mecanismo também bloquear posições boas?
- Quanto pode ser monetizado com níveis realistas de adoção?

#### Etapa B — Existe algum precursor público?

Somente se o teto justificar:

- `getSignaturesForAddress`.
- `getTransaction` com `meta.preTokenBalances` e `postTokenBalances`.
- Transferências SPL anteriores ao sinal.
- Estados históricos de liquidez quando disponíveis.
- Dados históricos de criação e movimentação de pools.

A disponibilidade gratuita de inventário histórico completo não está demonstrada. Não usaria a distribuição atual dos holders para explicar retroativamente um rug de outubro.

**Critério proposto de PARAR:**

- Se até o oráculo perfeito, sob adoção de 25% e captura de 20% do benefício, não alcançar 340,2 SOL/mês; ou
- Se não for possível reconstruir os precursores de forma point-in-time em pelo menos 80% do capital da amostra no orçamento gratuito; ou
- Se a redução de perdas vier acompanhada de uma perda igual ou maior dos ganhos eliminados.

Essa ideia testa uma coisa fundamental: **existe um mercado economicamente grande para proteção antes de tentarmos construir a proteção?**

Minha suspeita é que ela morra já na primeira etapa, considerando somente o universo das carteiras perdedoras. Poderia sobreviver se as perdas evitáveis dentro das próprias vencedoras forem substanciais.

---

## 6. Ideia nº 3 — Mudar a competição: LP com subsídio externo programável

Essa é a mais distante do que vocês investigaram até agora.

A pergunta é:

> Por que insistimos em capturar exclusivamente taxas de traders se existem protocolos dispostos a pagar diretamente para que a liquidez exista?

Em alguns ecossistemas, a remuneração de LP inclui:

- Taxas de negociação.
- Emissões de incentivos.
- Programas de mineração de liquidez.
- Recompensas direcionadas a faixas ativas.
- Incentivos adicionais financiados por emissores.

Existe uma diferença econômica entre um pool que paga 2% porque o token está explodindo e um pool que paga uma remuneração adicional porque existe um orçamento programado de aquisição de liquidez.

### O mecanismo econômico

Eu procuraria um mercado no qual o incentivo externo seja:

1. Financiado por terceiros.
2. Público e verificável em contrato.
3. Distribuído segundo uma regra mecânica.
4. Reivindicável sem negociação privada.
5. Vinculado a liquidez efetivamente utilizada.
6. Pago em um ativo que tenha liquidez de saída.

A operação passaria a ser:

$$
\text{Resultado} =
\text{Taxas}
+\text{Incentivos realizáveis}
-\text{LVR}
-\text{Custos}
-\text{Perda de inventário residual}
$$

Com cuidado para não contabilizar duas vezes perdas que já estejam incluídas na medida de LVR ou no PnL da posição.

Isso muda a origem do dinheiro.

### Quem está pagando?

- Tesourarias de protocolos.
- Emissores interessados em liquidez.
- Participantes que absorvem a diluição associada às emissões.
- Traders que pagam taxas.

O subsídio pode ser um custo deliberado de aquisição de mercado, não uma ineficiência matemática que depende de prever preços.

### Onde procurar

| Ecossistema | Interesse estrutural | Principal problema |
|---|---|---|
| **LFJ Liquidity Book** | Mecânica de bins conceitualmente próxima da DLMM | Verificar escala de incentivos e profundidade |
| **PancakeSwap V3 / BNB Chain** | Possíveis incentivos associados a liquidez concentrada | Competição e toxicidade dos lançamentos |
| **Uniswap V4 / Base** | Hooks capazes de definir regras diferenciadas de remuneração | Fragmentação e dependência do desenho de cada pool |
| **Aerodrome Slipstream** | Emissões e incentivos para liquidez concentrada | Concorrência e diluição das recompensas |
| **HyperEVM** | Ecossistema de negociação e aplicações financeiras integradas | Liquidez e incentivos precisam ser medidos |

São universos candidatos, não confirmação de programas lucrativos vigentes.

Na Aero, isso também precisa ser distinguido da D-049: aquela decisão encerrou a hipótese de gestor de alocação de votos. Aqui estamos falando de **fornecimento de liquidez remunerado por incentivos externos**, não de escolher onde votar.

### Por que os bots da Meteora não drenaram isso?

Porque é outra estrutura de remuneração, em outros contratos e possivelmente outras redes.

Mas os concorrentes seriam gestores profissionais de liquidez concentrada, auto-compounders e fundos especializados em emissões.

Não tenho evidência de que essa concorrência seja menor.

### Conta até US$ 20 mil/mês

Aqui a barreira de escala é brutal.

#### Operando capital próprio

| Retorno líquido mensal hipotético | Capital próprio necessário |
|---:|---:|
| 1% | US$ 2 milhões |
| 2% | US$ 1 milhão |
| 3% | US$ 667 mil |
| 5% | US$ 400 mil |
| 10% | US$ 200 mil |

#### Operando um vault com taxa de performance de 20%

| Retorno líquido mensal do motor antes da performance fee | TVL necessário |
|---:|---:|
| 1% | US$ 10 milhões |
| 2% | US$ 5 milhões |
| 3% | US$ 3,33 milhões |
| 5% | US$ 2 milhões |

Essas contas pressupõem que o desempenho seja elegível para cobrança de performance, sem considerar meses negativos, recuperação de drawdown, auditoria e demais despesas.

#### O problema da diluição dos incentivos

Se um pool distribui US$ 100 mil por mês em incentivos e possui US$ 2 milhões de liquidez elegível:

- Retorno bruto simplificado: 5% ao mês.
- Adicionando US$ 500 mil: 4% ao mês.
- Adicionando US$ 2 milhões: 2,5% ao mês.
- Adicionando US$ 5 milhões: 1,43% ao mês.

Isso antes de perdas econômicas e outros custos.

Aqui a diluição relevante é da liquidez elegível aos incentivos, que pode ser muito diferente do TVL total do pool.

### Onde provavelmente morre

- O token de recompensa perde valor.
- As emissões acabam.
- O capital concorrente chega em massa.
- O LP perde mais em inventário do que recebe.
- O programa depende de aprovação discricionária ou relacionamento comercial.
- A capacidade não comporta milhões em TVL.

É perfeitamente possível que a soma de todos esses mecanismos não gere uma oportunidade melhor que uma estratégia simples de renda passiva.

### Kill-fast gratuito — 1 a 2 dias

Começaria pelo **LFJ Liquidity Book**, por proximidade mecânica, sem executar uma varredura de cinco redes.

Fontes candidatas:

- [Documentação LFJ](https://developers.lfj.gg/).
- [Repositório oficial Joe V2](https://github.com/traderjoe-xyz/joe-v2).
- [DefiLlama Yields](https://yields.llama.fi/pools), como descoberta inicial, não como prova de retorno.
- RPC público da rede correspondente.
- Eventos e contratos públicos de recompensas efetivamente ativos.

**Primeira etapa: nenhuma posição simulada.**

Levantar:

1. Incentivos distribuídos nos últimos 30 dias.
2. Calendário futuro de emissões já financiadas.
3. Ativo de pagamento e liquidez disponível para venda.
4. Liquidez concorrente elegível.
5. Fração capturável sem representar mais de 10% dessa liquidez.

**Critério proposto de PARAR antes de calcular retorno de LP:**

- Se os incentivos mensais efetivamente realizáveis do universo forem inferiores a **US$ 1 milhão**, considerando que queremos capturar no máximo 10% e cobrar 20% de performance sobre essa contribuição; ou
- Se os incentivos dependerem de KYC, aprovação discricionária ou negociação manual; ou
- Se a remuneração não puder ser reconstruída por dados públicos gratuitos; ou
- Se não houver duração ou recorrência suficiente para justificar o custo de desenvolvimento.

US$ 1 milhão é um filtro de tamanho para a hipótese de negócio sustentada pelo subsídio isolado:

$$
US\$1.000.000\times10\%\times20\%=US\$20.000
$$

Mesmo atingir esse teto não bastaria: a contribuição de taxas e as perdas do LP ainda poderiam tornar o resultado negativo.

---

## 7. A investigação que eu faria antes de qualquer uma dessas três

Existe uma análise que considero mais valiosa que qualquer novo filtro de moeda.

**Uma autópsia econômica das perdas por episódio, não por carteira.**

Vocês já possuem:

- 78.229 posições em outubro e novembro.
- 52.385 posições no recorte de dezembro.
- Centenas de carteiras.
- Identificação de pools e moedas.
- Informações de depósitos, saques, duração e taxas.

São 130.614 registros de posição somando os dois recortes.

Eu tentaria responder:

> Os vencedores ganham porque geram mais receita em condições normais ou porque estão menos expostos a episódios específicos de grandes perdas?

#### O teste estrutural

Congelaria as classificações feitas com dados anteriores e decomporia o resultado futuro em quatro partes:

| Componente | Pergunta |
|---|---|
| Frequência | As vencedoras entram em menos episódios ruins? |
| Severidade | Quando participam de episódios ruins, perdem menos? |
| Dimensionamento | Colocam menos SOL nesses episódios? |
| Receita normal | Ganham mais quando excluímos os episódios extremos de ambos os grupos? |

A unidade de análise seria **moeda × episódio temporal de deterioração**, com operações simultâneas agrupadas, evitando contar o mesmo colapso como dezenas de observações independentes.

Depois faria uma comparação de exposições:

```text
Mesmo evento de deterioração
               │
       ┌───────┴────────┐
       ▼                ▼
   Vencedoras       Perdedoras
       │                │
  Estavam lá?       Estavam lá?
  Quanto SOL?       Quanto SOL?
  Desde quando?     Desde quando?
  Quanto perderam?  Quanto perderam?
```

#### Por que isso importa?

Porque o resultado determina qual problema merece ser resolvido.

| Resultado da decomposição | Interpretação possível |
|---|---|
| Vencedoras aparecem menos em eventos ruins | Seleção ou elegibilidade |
| Aparecem igualmente, mas comprometem menos capital | Dimensionamento de risco |
| Aparecem igualmente e perdem menos por SOL | Execução ou exposição mais fina |
| Tudo desaparece após retirar poucos extremos | Persistência frágil, concentração ou sorte |
| Vencedoras capturam raros episódios extremamente positivos | Problema de identificar a cauda positiva |

Existe inclusive uma quinta possibilidade que precisa ser levada muito a sério.

**O ganho pode estar na captura de eventos positivos raríssimos, não na prevenção de eventos negativos.**

A remoção do 1% de posições mais lucrativas levando dezembro a −0,10% é um alerta nessa direção.

Se for isso, um filtro anti-rug pode piorar a estratégia justamente porque bloqueia os mesmos ambientes voláteis que produzem os poucos eventos extremamente lucrativos.

Por isso, eu faria a decomposição antes de construir qualquer classificador de toxicidade.

É um diagnóstico exploratório que, em princípio, pode aproveitar o material já armazenado, sujeito à cobertura existente. Não forneceria uma regra operacional validada, pois os resultados desses períodos já foram vistos.

---

## 8. Qual a chance de sobrevivência de cada ideia?

Não existe base para atribuir probabilidades estatísticas honestas de sucesso comercial às três ideias. Fazer isso seria repetir o problema do início do Maelstrom, quando recebemos estimativas de retorno e probabilidades sem sustentação.

Posso, no entanto, apresentar minha avaliação qualitativa independente:

| Critério | Captura de rotas | Risk Firewall | Subsídios externos |
|---|---|---|---|
| Mecanismo econômico identificável | Alto | Alto | Alto |
| Diferença em relação ao que já testaram | Alta | Alta | Alta |
| Possibilidade de teste inicial gratuito | Média | Alta | Alta |
| Independência de previsão direcional | Parcial | Alta | Parcial |
| Independência de audiência | Alta com capital próprio | Baixa | Alta com capital próprio |
| Compatibilidade com capital próprio pequeno | Média | Alta | Baixa |
| Possibilidade de automação | Alta | Alta | Alta |
| Risco de competição profissional | Alto | Médio | Alto |
| Evidência atual de US$ 20 mil/mês | Nenhuma | Nenhuma | Nenhuma |
| Minha prioridade | **1ª** | **2ª** | **3ª** |

A taxa de sobrevivência que eu exigiria medir seria econômica: fração de oportunidades que continuam positivas após custos, diluição e exclusão dos maiores contribuidores, repetida em períodos futuros. Não uma probabilidade inventada agora.

---

## 9. O que eu não faria

Mesmo com tudo isso, eu não:

- Testaria mais dezenas de combinações de filtros.
- Reabriria o formato Spot versus Bid-Ask.
- Faria uma nova versão de copy trading de LP.
- Migraria para BNB Chain simplesmente porque existe a expectativa de haver menos bots.
- Construiria um vault antes de provar a vantagem econômica.
- Investiria semanas reconstruindo holders sem calcular o teto financeiro da proteção.
- Usaria janeiro para testar diferentes hipóteses escolhidas depois de ver os meses anteriores.

Também não confundiria os 5,1 milhões de SOL movimentados mensalmente com TVL disponível, nem as 65.877 SOL em taxas com lucro distribuível.

---

## 10. Meu veredito final

Vou ser brutalmente honesto.

**Se a pergunta é se eu colocaria hoje meu dinheiro ou três meses de engenharia nessa mina, a resposta é não.**

A D-048 continua sendo uma decisão racional.

Mas, se a pergunta é se eu acredito que todas as possibilidades estruturais foram intelectualmente esgotadas, minha resposta também é não.

Eu separaria assim:

| Frente | Meu veredito |
|---|---|
| LP One-Sided SOL convencional | **ENCERRAR** |
| Copy trading de LP | **ENCERRAR** |
| Otimização de parâmetros de LP | **ENCERRAR** |
| Mais filtros retrospectivos de pool | **ENCERRAR** |
| Decomposição econômica de episódios extremos | Potencial diagnóstico offline |
| Liquidez capaz de alterar roteamento entre DEXs | Hipótese nova que merece discussão |
| Infraestrutura de proteção para LPs | Verificar primeiro o teto econômico |
| Liquidez subsidiada em outras redes | Verificar primeiro o tamanho do mercado |

**A única ideia pela qual eu argumentaria mais fortemente é a primeira: liquidez marginal capaz de conquistar fluxo de outras DEXs.**

Porque ela questiona uma premissa econômica dos experimentos anteriores, em vez de simplesmente procurar parâmetros melhores.

E a conexão mais importante que enxergo entre as pesquisas do Maelstrom é esta:

> Na Solana, vocês tentaram prever para onde o dinheiro iria. Na Hyperliquid, tentaram descobrir quem sabia para onde o dinheiro iria. Na Meteora, tentaram ganhar fornecendo liquidez por onde o dinheiro passava. Talvez exista uma quarta possibilidade: descobrir onde a própria presença do capital de vocês muda o caminho que o dinheiro escolhe percorrer.

Essa é uma hipótese de microestrutura genuína. Pode morrer em 48 horas por falta de capacidade ou excesso de seleção adversa. Mas tem um mecanismo econômico falsificável, sem depender de prever uma memecoin vencedora ou de ganhar uma corrida de microssegundos.

**Base da revisão:** [D-041](2026-12-28-meteora-lp-realizado-report.md), [D-042](2026-12-29-meteora-custo-de-venda-report.md), [D-043](2026-12-29-meteora-confirmacao-report.md), [D-044](2026-12-30-meteora-persistencia-report.md), [D-046](2026-12-30-meteora-mecanica-report.md), [D-048](2026-12-30-meteora-taxa-recente-report.md) e [decisões vigentes](../../DECISIONS.md).

Não executei novos experimentos, não coletei dados de mercado nem alterei D-048. Os cálculos das três propostas são cenários de viabilidade e condições necessárias, não resultados medidos ou projeções de rentabilidade.
