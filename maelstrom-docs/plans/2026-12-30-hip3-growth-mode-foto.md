# Fornecer liquidez no HIP-3 Growth Mode: foto barata (D-050)

**Status:** **aprovado pelo fundador** (2026-12-30), nos quatro pontos. Script e testes publicados antes de qualquer consulta. v5b, v6 e gravador intocados.

**Pergunta:** quem deixa ordens no livro desses mercados ganha mais do que perde quando o preço anda logo depois da negociação?

**Meta:** US$ 20 mil por mês, com no máximo **5%** do volume dos makers.

## Taxa do maker
Pela [tabela e fórmula oficiais](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees), com a fatia do criador em 1,0, que valia para todos os 186 mercados em Growth Mode em 23/12:

| Faixa | Volume real em 14 dias, só em Growth Mode | Maker paga |
|---|---:|---:|
| **0: onde começaríamos** | zero | **0,30 bp** |
| 1 | > US$ 50 milhões | 0,24 bp |
| 2 | > US$ 250 milhões | 0,16 bp |
| **3: onde estaríamos na meta** | > US$ 1 bilhão | **0,08 bp** |
| 4 | > US$ 5 bilhões | zero |

- **O volume em Growth Mode conta só 10%** para subir de faixa. Por isso os valores são dez vezes os da tabela oficial.
- **Desvantagem de quem chega:** um maker grande paga zero e nós, 0,30 bp.
- **Descontos por HYPE em stake** ficam fora, porque exigem capital.

## O que o disco já mostra
Volume de um dia e preços de 23/12. "Meio spread" é a metade da distância entre compra e venda, o máximo que se ganha no topo do livro.

| Mercado | Volume no dia | Meio spread no topo | Menos a taxa de 0,30 |
|---|---:|---:|---:|
| ANT | US$ 543 mi | 0,33 bp | +0,03 |
| XYZ100 | US$ 326 mi | 0,18 bp | **−0,12** |
| SP500 | US$ 255 mi | 0,07 bp | **−0,23** |
| NVDA | US$ 142 mi | 0,37 bp | +0,07 |
| TSLA | US$ 10 mi | 0,26 bp | **−0,04** |

- **Nos dois índices, o maker novo perde no topo do livro mesmo que o preço não ande contra ele.**
- **Mercados com spread largo são pequenos:** só US$ 254 milhões por dia, 10% do total, têm meio spread acima de 1 bp, medido pelo preço de impacto.
- **O volume não impede a meta:** com US$ 2,5 bilhões por dia, 5% rendem US$ 20 mil por mês se sobrar **0,054 bp**. O problema é sobrar.

É um retrato de um instante. Ordens grandes atravessam vários níveis e pagam mais que o topo, então isso sozinho não autoriza PARAR.

## Parte 1: retrato de taxa, spread e volume
Até **80 consultas** gratuitas:
- situação dos mercados, Growth Mode e fatia do criador;
- volume diário dos últimos 28 dias, para não depender de feriado;
- livro de ofertas.

**Escolha dos mercados:** os **20** com maior volume × (meio spread de impacto − 0,30 bp). São aqueles em que poderia sobrar dinheiro.

**PARAR já aqui** se 5% do volume desses mercados, com esse meio spread e **sem nenhuma perda por movimento de preço**, não alcançar US$ 20 mil por mês. Pelos brutos de 23/12, deve passar: essa conta generosa dá cerca de US$ 180 mil.

## Parte 2: o que sobra depois que o preço anda
Uma conexão pública ao vivo recebe negócios e melhores ofertas dos 20 mercados. A mensagem de cada negócio traz comprador e vendedor, então dá para saber **quem era o maker**.

**Margem do maker** = quanto o preço médio, **60 segundos depois**, está a favor dele, menos a taxa.

### Quando
Dez blocos de 2 horas, no horário de Brasília, com o computador ligado e sem suspender:

| Dia | Blocos | Uso |
|---|---|---|
| Sáb. 02/01 | 14:00 | escolher |
| Seg. 04/01 | 11:30 · 15:30 · 22:00 | escolher |
| Ter. 05/01 e qua. 06/01 | 11:30 · 15:30 · 22:00 | **medir** |

11:30 é a abertura de Nova York; 22:00 cobre o pregão da Coreia, que tem ações entre os maiores mercados. Evito 31/12 e 01/01.

### Quem representa a gente
**Os makers fora dos 5 maiores de cada mercado.** Os maiores podem ter taxa zero e máquinas mais rápidas. Mesmo assim é uma régua **generosa:** esses makers já têm experiência, e a conta supõe sair da posição no preço médio, sem custo.

### Regra
1. Com sábado e segunda, escolho os mercados em que esse grupo teve margem positiva.
2. Com terça e quarta, meço a margem **só neles**. Assim, escolher os vencedores não infla o resultado.
3. Renda = 5% do volume mensal de cada mercado × margem medida.

| Veredito | Condição |
|---|---|
| **PARAR** | menos de US$ 20 mil por mês **mesmo com a taxa da Faixa 3** |
| **SEGUE** | US$ 20 mil ou mais **com a taxa da Faixa 0**, e margem acima de zero no limite inferior de 95% |
| **INCONCLUSIVO** | o que ficar no meio; ou menos de 8 blocos, ou mais de 5% do tempo sem dados |

O intervalo de 95% sorteia trechos de 15 minutos, não negócios isolados.

**Se nenhum mercado passar na escolha: PARAR.**

### Informativos
- Margem em 5 segundos e em 5 minutos.
- Todos os makers, e os 5 maiores.
- Quanto do volume os 5 maiores concentram.
- Dia, noite e fim de semana separados.

## Limites de operação
- **Desta máquina,** depois de confirmar IP diferente do da OCI. Uma conexão, até 40 assinaturas e 3 reconexões por bloco.
- **403, 429 ou outro bloqueio:** para e avisa. Sem conta, chave, ordem ou capital.
- **Disco:** até 2 GB; para se o espaço livre cair abaixo de 5 GB. Brutos fora do git.
- Script, regra e testes simulados são publicados **antes** da coleta.

## Chances, com franqueza
**Baixas.** Nos maiores mercados sobra quase nada antes de o preço andar, a taxa nos põe atrás dos grandes, e a [documentação](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/market-making) diz que não há programa especial para makers. O que pode salvar são mercados médios, com spread maior e menos concorrência.

**O teste serve mais para descartar do que para aprovar.** Se o maker médio não ganha, nós também não. Se ele ganha, ainda não sabemos se ganharíamos.

## O que SEGUE não prova
- Que nossas ordens seriam executadas: a posição na fila não é medida.
- Que teríamos velocidade para cancelar a tempo.
- Que o Growth Mode continua: o criador pode mudá-lo, com espera de 30 dias por mercado.

SEGUE só permite propor um estudo de fila e velocidade, com novo aval. Não autoriza robô, conta ou capital. Operar exigiria validação jurídica fora do Brasil.

## Fora do escopo
Mercados sem Growth Mode, como o ouro; arbitragem entre criadores, já [encerrada](../raw/processed/2026-12-24-hip3-xyz-io-report.md); prever preço; e seguir carteiras.

## Pontos para o fundador revisar
1. **Teto de 5%** do volume dos makers.
2. **Makers fora dos 5 maiores** como nossa régua, medidos em 60 segundos.
3. **Duas taxas na regra:** Faixa 0 para SEGUE, Faixa 3 para PARAR.
4. **Dez blocos entre 02 e 06/01,** com o computador ligado nesses horários.

## Regras do script, fixadas antes dos dados
Código em `tools/hyperliquid/hip3_maker.py`, com 16 testes simulados.

- **Pré-seleção:** o volume de 28 dias é pedido só para os 40 mercados com maior potencial no volume de um dia; deles saem os 20. Sem isso, o teto de 80 consultas não daria.
- **Quem é o maker:** o lado oposto ao agressor, que o canal informa. Confiro com o topo do livro logo antes do negócio; se menos de 90% baterem, INCONCLUSIVO.
- **5 maiores:** por volume como maker em cada mercado, refeitos em cada etapa.
- **Escolha e medição usam a mesma taxa:** a lista da Faixa 0 e a da Faixa 3 podem ser diferentes.
- **Bloco válido:** pelo menos 90% das 2 horas com conexão. O limite de 5% de perda vale para a soma dos blocos válidos.
- **Queda de conexão:** negócio cujo preço futuro cai depois de uma queda fica sem margem, não é adivinhado.
- **Gravação extra:** 5 minutos após cada bloco, para medir os últimos negócios.
- **Mercado escolhido que não negociar na medição** vale zero.

## Resultado da Parte 1: SEGUE
**2026-12-30, 13:27 de Brasília.** 71 das 80 consultas, sem bloqueio, IP diferente do da OCI.

- **Conta da regra:** US$ 129 mil por mês com 5% do volume e nenhuma perda por movimento de preço. Precisava de US$ 20 mil.
- **Com o spread do topo do livro,** mais realista e só informativa: **US$ 24 mil**.
- **Parte da folga vem de mercados minúsculos,** com menos de US$ 1,5 milhão por dia e spread enorme: 7 dos 20.
- **Taxa confirmada:** 0,30 bp na Faixa 0 nos 20 mercados. São 206 mercados em Growth Mode, com US$ 2,0 bilhões no dia.

Dados: [`snapshot.json`](../raw/processed/2026-12-30-hip3-maker/snapshot.json). A Parte 2 grava os dez blocos de 02 a 06/01.
