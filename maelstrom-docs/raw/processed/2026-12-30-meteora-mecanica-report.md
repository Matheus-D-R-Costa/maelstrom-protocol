# LP só com SOL na Meteora: a mecânica explica o ganho? (D-046) — PARAR nas duas

**Data:** 2026-12-30. **Plano e regra:** [mecânica](../../plans/2026-12-30-meteora-mecanica.md). **Script:** [`mechanics.py`](../../../tools/meteora/mechanics.py), sem mudança desde antes do primeiro retorno. **Resultados:** [cobertura](2026-12-30-meteora-mecanica/coverage.json), [outubro](2026-12-30-meteora-mecanica/october.json) e [diagnóstico](2026-12-30-meteora-mecanica/november.json). **Consultas:** zero.

**Veredito pela regra: PARAR em formato e em situação na abertura.** Nenhuma das cinco candidatas cumpriu as condições em outubro. Por isso, **novembro não foi calculado para elas** e continua sem uso nessas perguntas.

**A pista das taxas também não se confirmou:** as vencedoras recebem mais taxa por depósito porque ficam mais tempo, não porque são mais eficientes por hora.

## Cobertura: passou
39 carteiras Spot e 121 Bid-Ask com cadeias em novembro, 63% dos depósitos, e hábito repetido em 90% e 91% das posições reconhecidas.

## Outubro: as cinco candidatas
Diluição de 3%, que é a da escolha. Formato é medido por cadeia e capital usado; situação, por perna.

| Candidata | Retorno | Pior intervalo de 95% | Sem 5 carteiras | Sem 5 moedas | Nossa parte (SOL/mês) | Por que falhou |
|---|---|---|---|---|---|---|
| **Spot** | +0,23% | −0,26% a +0,69% | −0,02% | −0,14% | 717 | poucas carteiras e moedas |
| **Bid-Ask** | −0,03% | −0,44% a +0,30% | −0,22% | −0,24% | −75 | sem ganho |
| **Primeira entrada** | +0,03% | −0,17% a +0,18% | −0,07% | −0,04% | 64 | pior que as outras e pequena |
| **Após subida** | +0,11% | −0,05% a +0,24% | +0,04% | **−0,0004%** | **299** | moedas e tamanho, por pouco |
| **Após queda** | +0,21% | −0,04% a +0,49% | +0,004% | +0,04% | 126 | tamanho |

| Nossa parte (SOL/mês) | Pior caso | 3% | Sem diluição |
|---|---|---|---|
| Spot | 122 | 717 | 1.011 |
| Bid-Ask | −548 | −75 | 158 |
| Primeira entrada | −122 | 64 | 156 |
| Após subida | 76 | 299 | 408 |
| Após queda | 81 | 126 | 149 |

A nossa parte do formato é projetada para o mercado inteiro, como dizia o plano, e por isso é otimista.

## O que o resultado diz
- **Spot parece melhor que Bid-Ask,** na direção da pista, mas depende de poucos: sem 5 das 48 carteiras, o ganho some.
- **Reabrir parece melhor que entrar pela primeira vez, mas o mérito é da moeda.** Na mesma moeda e no mesmo dia, a vantagem de reabrir após subida cai de +0,06% para +0,01%, e a de reabrir após queda, de +0,14% para −0,01%. As pessoas reabrem onde já está dando certo; a reabertura em si não mostrou ganho.

## Diagnóstico: as taxas na mesma moeda e no mesmo dia
Novembro, com vencedoras e perdedoras definidas por outubro. Os grupos já eram conhecidos; não muda veredito.

| Vencedoras menos perdedoras | Todas | Sem os 5 extremos de cada lado |
|---|---|---|
| Taxas por SOL depositado | +0,03 ponto | +0,18 ponto |
| **Taxas por SOL e por hora** | **−0,06 ponto** | **−0,13 ponto** |
| Preço por SOL depositado | +0,32 ponto | −0,06 ponto |

- **Por hora, a vantagem em taxas desaparece.** O que restava por depósito vem do tempo de permanência.
- **Nem a diferença simples de taxas é firme:** +0,22 ponto por depósito, com intervalo de −0,28 a +0,95.
- **Correção:** na conversa anterior, o agente disse que a vantagem em taxas continuava sem os extremos. O número estava certo, mas era por depósito e sem intervalo. Não era sinal de eficiência.

## Informativo: a taxa de rede importa
| Cadeias de outubro (diluição de 3%) | Rede de 0,005 SOL | Rede de 0,002 SOL |
|---|---|---|
| 1 perna | −0,27% | −0,22% |
| 2 a 5 pernas | +0,22% | +0,31% |
| 6 ou mais | +1,52% | +1,70% |

**Cadeia longa não é regra:** ela só fica longa quando o preço não cai. Escolher por isso seria usar o futuro.

**O custo menor mudaria a etapa de outubro.** Com 0,002 SOL, "após subida" chegaria a 380 SOL por mês e cumpriria as condições para ir a novembro. A regra fixou 0,005 antes, então o PARAR fica. Dois motivos para não reabrir:
- no pior caso de diluição, ela ficaria em 158 SOL, abaixo da régua;
- a vantagem na mesma moeda e dia é quase zero, e a regra de novembro exigia que fosse positiva.

**Outro quase, visto só depois:** juntar as duas reaberturas daria +0,13% e 425 SOL por mês com diluição de 3%, também cumprindo as condições de outubro. Não era candidata, tem o mesmo problema de moeda e dia, e fica em 157 SOL no pior caso.

## Conferência
Conta refeita com código separado: retorno, retiradas e nossa parte das candidatas bateram. 14 testes, incluindo a recuperação do formato a partir de faixas simuladas.

## Recomendação do agente
1. **Respeitar o PARAR** e encerrar formato e situação na abertura.
2. **Ir para o próximo item da lista fechada:** proteção com short em perpétuo. O preço tira perto de 1% do depósito, e as taxas devolvem um pouco mais. É o único item que ataca essa perda.
3. **Começar por um teste de tamanho,** antes de qualquer conta de retorno: quanto dos depósitos está em moedas que têm perpétuo? Se for pouco, encerra barato.

## Limites
- Um mês de dados decidiu a proposta, com intervalos largos. PARAR significa que a regra não foi demonstrada, não que o efeito seja zero.
- O formato é da carteira, não de cada posição.
- Depósitos com memecoin não aparecem nas cadeias.
