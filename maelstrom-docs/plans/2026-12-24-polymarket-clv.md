# CLV de especialistas na Polymarket, só com dados em disco (D-035)

**Status:** executado em 2026-12-24, **PARAR** ([relatório](../raw/processed/2026-12-24-polymarket-clv-report.md)). Aprovado pelo fundador com um ajuste na nota de seleção e congelado antes de calcular qualquer CLV de carteira. Zero consultas de API; v5b e v6 intocadas.

**Pergunta:** carteiras cujas compras antecederam alta do preço até o início do jogo em janeiro–maio de 2026 repetem isso em junho–novembro, o bastante para pagar os custos de quem entra 5 minutos depois?

**CLV (*closing line value*):** quanto o preço andou a favor da compra até o fechamento. Aqui, o fechamento é o início marcado do jogo. Tudo é medido em centavos por cota.

## O que já foi visto
Só estrutura: horários, contagens, e oscilação e *spread* por mercado, sem ligar preço a carteira e sem olhar a direção média.

- **O `end` marca o início nos jogos.** Não existe campo próprio de horário de jogo em disco, mas o preço oscila de 0,1¢ a 0,65¢ a cada 15 minutos antes do `end` e 5,7¢ logo depois.
- **Há exceções.** Em cerca de um terço dos jogos o `end` marca o fim ou uma data distante. O filtro 2 abaixo os retira usando só horários.
- **Oscilação até o início:** desvio de 2,2¢ a 4,2¢, conforme a antecedência; mediana de 1¢. Só 19% a 43% dos mercados andam mais de 1,75¢.
- **Custo médio:** taxa de cerca de 1,07¢ (alíquota de 5%) mais 0,5¢ de meio *spread*, ou seja, **cerca de 1,6¢**.
- **Consequência:** o seguidor precisa de quase meio desvio-padrão de vantagem por aposta. É uma barra muito alta, e o resultado mais provável é PARAR.

Os resultados 0/1 das 82 carteiras de D-025 neste período já são conhecidos. O resultado principal também será mostrado sem elas.

## Dados
Pasta `raw/processed/2026-12-23-polymarket-carteiras/`: 4.046.839 compras *taker* em 1.062 mercados. Não há vendas, ordens *maker* nem livro de ofertas. Cada arquivo começa na entrada sorteada em D-025, então a "primeira compra" é a primeira **visível**.

## Mercados do teste principal
1. Jogos, pelo título: `vs`, `O/U`, `Spread`, `win on 20xx-`, `end in a draw` ou `Both Teams`.
2. Último negócio entre 45 minutos e 6 horas depois do `end`.
3. Negócio nos dois lados nos 30 minutos antes do `end`.

Sobram **415 mercados**: 217 com início até 31/05 (seleção) e 198 a partir de 01/06 (teste).

## Medida
- **Entrada:** primeira compra visível da carteira no mercado dentro da faixa de 10¢ a 90¢.
- **Seguidor:** primeira compra de **outra** carteira no mesmo lado, de 5 a 35 minutos depois. Precisa ocorrer pelo menos **1 hora antes** do início.
- **Preço justo:** meio entre a última compra de um lado e 1 menos a última compra do outro, com até 30 minutos de idade. As compras da própria carteira ficam fora, também no fechamento.
- **CLV bruto:** preço justo no fechamento menos preço justo na hora do seguidor.
- **CLV líquido:** preço justo no fechamento menos o preço pago pelo seguidor e a taxa `0,05 × p × (1 − p)`. O meio *spread* já está no preço pago. A taxa vale para todos os mercados, inclusive os isentos na época, porque um Vault pagaria a regra atual.

O CLV líquido supõe segurar até a resolução, que não cobra saída, e que o preço de fechamento é justo.

## Seleção, congelada antes de abrir junho–novembro
Carteiras elegíveis em janeiro–maio:
- pelo menos 5 horários de início diferentes;
- compras nos dois lados em no máximo 30% dos mercados;
- aposta mediana por mercado de pelo menos US$ 5.

São **2.132 carteiras**. A nota é o CLV **bruto do seguidor a +5 min**, puxado para a média geral conforme o número de horários de início: `n ÷ (n + k)`, com `k` = variância dentro das carteiras ÷ variância entre elas, estimado só em janeiro–maio. Se a variância entre carteiras for zero ou negativa, usa-se `k = 50`. Escolhem-se os **20% do topo**.

**Por que o bruto (ajuste do fundador):** a taxa custa 1,25¢ a 50¢ e só 0,53¢ a 12¢ ou 88¢. Pelo líquido, a nota premiaria quem aposta perto dos extremos, sem habilidade. O preço justo a +5 min existe em 98,4% das entradas, então não é preciso usar o preço pago. O veredito segue 100% no CLV líquido.

A nota parte do preço do seguidor, não da entrada. Assim, quem só empurra o próprio preço não pontua.

## Critério
Vale só o grupo escolhido, com seguidor a +5 min, em junho–novembro. Cada lado de cada mercado tem peso 1, dividido entre as entradas nele. O intervalo de 95% é o mais largo entre reamostrar por horário de início e por carteira.

**PASSAR**, se tudo valer:
- pelo menos 150 entradas, 100 lados de mercado e 60 horários de início;
- CLV líquido médio ≥ **+0,5¢**, com o intervalo acima de zero;
- melhor que 95% de 1.000 grupos do mesmo tamanho sorteados entre os elegíveis;
- junho–agosto e setembro–novembro positivos;
- nenhum horário com mais de 25% do ganho.

**PARAR:** amostra mínima atingida e CLV líquido médio **≤ 0**, ou não superior à média dos grupos sorteados.

**INCONCLUSIVO:** o resto. Nova coleta exigiria outra decisão.

**Amostra esperada**, simulada com grupos sorteados: cerca de 440 entradas, 167 lados e 91 horários. Com isso, o menor efeito detectável fica perto de **1,2¢**. Um líquido real entre 0 e 1,2¢ pode terminar INCONCLUSIVO.

## Reportado sem decidir
Nada aqui muda o veredito.

- **Tamanho da aposta (hipótese 7):** 20% do topo em cada faixa, US$ 5 a 100 (1.567 carteiras) e US$ 100 ou mais (565), e a diferença entre elas.
- **Teto para cotar como *maker* (hipótese 6):** o CLV bruto. Se a média for ≤ 0, a hipótese morre junto. Se o intervalo contiver zero, não há evidência. Se for positivo, é só um teto: ignora fila, execução e seleção adversa.
- **Fluxo agregado (hipótese 5):** compras de cada lado ponderadas pela nota, contra o movimento até o fechamento.
- **Auto-impacto:** a mesma seleção usando o preço de entrada da carteira, e quanto o preço andou entre a entrada e o seguidor.
- **Sensibilidade:** seguidor a +1 min; folga de 2 horas; sem quem compra dos dois lados em qualquer mercado; sem as 82 carteiras de D-025; por categoria de esporte.
- **Fora de jogos:** 262 mercados (166 e 96), com horizonte fixo de +1 h e +6 h.

## Limites
- Os mercados vieram das entradas de D-025, não de sorteio.
- Sem vendas em disco, não se vê quem saiu antes do início nem quem protege a aposta em outro mercado do mesmo jogo.
- Não há profundidade: o preço do seguidor pode não aguentar o tamanho de um Vault.
- PASSAR não prova lucro e não autoriza coleta, *shadow*, contrato nem capital.

Script: [`clv.py`](../../tools/polymarket/clv.py).

## Execução
1. Script e testes com dados inventados, em *commit* antes de rodar nos dados reais. O script repete as contagens desta página.
2. Uma única execução, relatório e *push*.
3. Se der **PARAR**, a tese de índice de especialistas na Polymarket é encerrada de vez, como combinado com o fundador.
