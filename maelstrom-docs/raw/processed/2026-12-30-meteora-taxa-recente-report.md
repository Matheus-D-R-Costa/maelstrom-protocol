# LP só com SOL na Meteora: entrar quando o pool está pagando muito (D-048) — PARAR, e a Meteora se encerra

**Data:** 2026-12-30. **Plano e regra:** [taxa dinâmica](../../plans/2026-12-30-meteora-taxa-dinamica.md). **Script:** [`recent_fee.py`](../../../tools/meteora/recent_fee.py), sem mudança desde antes do primeiro retorno. **Resultado:** [october.json](2026-12-30-meteora-taxa-recente/october.json), publicado antes de qualquer outra conta. **Consultas:** zero.

**Veredito pela regra: PARAR.** A candidata falhou em três das condições de outubro, as três por pouco. **Novembro não foi calculado** para ela.

**Era o último item da lista fechada.** Como o fundador decidiu antes do resultado, **a Meteora está encerrada**.

## Outubro
| Condição, com diluição de 3% | Exigido | Resultado | |
|---|---|---|---|
| Depósitos com medida | ≥ 70% | 88% | ok |
| Carteiras e moedas | ≥ 30 e ≥ 50 | 329 e 495 | ok |
| Retorno | > 0 | +0,10% | ok |
| Vantagem sobre a metade baixa | > 0 | +0,02% | ok |
| **Sem as 5 melhores carteiras** | > 0 | **−0,002%** | falhou |
| **Sem as 5 melhores moedas** | > 0 | **−0,004%** | falhou |
| **Nossa parte** | ≥ 340 SOL por mês | **296** | falhou |

No pior caso de diluição, nossa parte seria 14 SOL por mês. O intervalo de 95% do retorno vai de −0,07% a +0,26%.

## Por que não funciona
**O pool que paga mais também tira mais.**

| | Taxa recente alta | Taxa recente baixa |
|---|---|---|
| Taxas recebidas | 1,60% do depósito | 0,96% |
| Perda de preço | −1,32% | −0,76% |

O sinal acerta que as taxas vão ser maiores: +0,64 ponto. Mas a perda de preço cresce 0,56 ponto junto, e os custos levam quase todo o resto.

## A pista que parecia boa, e não é
Na mesma moeda e no mesmo dia, a vantagem foi de **+0,20%**, bem maior que a simples. Investiguei só em outubro, depois do resultado:

- **Vem de poucas moedas:** sem as 3 que mais ajudam, cai para +0,01%; sem 5, fica em −0,07%.
- **Some com a medida das outras carteiras:** +0,03%. Se o pool fosse a causa, deveria continuar.
- **O intervalo inclui zero:** −0,14% a +0,53% por moeda.

## A taxa de rede mudaria outubro
Com rede de 0,002 SOL por perna, a candidata teria cumprido as condições de outubro: retorno de +0,14%, +0,04% sem 5 carteiras, +0,04% sem 5 moedas e 416 SOL por mês. É a segunda vez que isso acontece; a primeira foi "após subida", na [D-046](2026-12-30-meteora-mecanica-report.md).

A regra fixou 0,005 antes, então o PARAR fica. O agente também não reabriria: no pior caso de diluição seriam 134 SOL, sem 10 carteiras o retorno volta a ser negativo, e a vantagem simples é de só +0,03%.

## Outros informativos
Diluição de 3%, rede de 0,005 SOL.

| Recorte | Retorno na alta | Retorno na baixa | Nossa parte |
|---|---|---|---|
| Só outras carteiras | +0,06% | +0,13% | 162 |
| Janela de 30 minutos | +0,10% | +0,09% | 277 |
| Taxa base de 1% a 2% | +0,16% | +0,09% | 94 |
| Taxa base de 2% a 5% | +0,08% | +0,05% | 148 |
| Preço caindo ou parado | +0,22% | −0,11% | 137 |
| Preço em alta média | −0,02% | +0,16% | −14 |
| Preço em alta forte | +0,10% | +0,17% | 163 |

Nenhum chega a 340 SOL, e a direção se inverte entre os recortes de preço.

## Conferência
- **Código separado:** grupos, retornos, vantagens, retiradas e nossa parte iguais.
- 9 testes novos, mais os 14 da D-046.

## Balanço da Meteora
| Pergunta | Resposta |
|---|---|
| O LP só com SOL ganha em média? | **Sim, pouco.** +0,15% líquido em outubro e novembro; +0,39% confirmado em dezembro, ambos sem descontar a nossa diluição ([D-042](2026-12-29-meteora-custo-de-venda-report.md), [D-043](2026-12-29-meteora-confirmacao-report.md)) |
| Dá para copiar as melhores carteiras? | Descartado pelo fundador; a cópia não era firme ([D-044](2026-12-30-meteora-persistencia-report.md)) |
| Idade, volume ou preço escolhem a moeda? | PARAR ([D-045](2026-12-30-meteora-moeda-etapa1-report.md)) |
| Formato ou momento da abertura? | PARAR ([D-046](2026-12-30-meteora-mecanica-report.md)) |
| Proteção com short? | PARAR ([D-047](2026-12-30-meteora-short-tamanho-report.md)) |
| Taxa recente? | PARAR (este relatório) |

**Em uma frase:** existe um ganho médio pequeno e real, mas não achamos regra simples, conhecida antes da entrada, que o aumente com tamanho e sem depender de poucas carteiras.

## Limites
- **PARAR não prova efeito zero.** Significa que a regra não foi demonstrada.
- **A taxa dinâmica isolada nunca foi medida.** Foi uma escolha do plano.
- **A diluição real nunca foi medida,** e o resultado é sensível a ela.
- **Um mês** decidiu este item.

## O que fica guardado
- **Dezembro** foi usado em D-043 e D-044 e não foi tocado por D-046, D-047 ou D-048.
- **Janeiro** não será coletado: não há regra para confirmar.
- Scripts, testes e dados continuam no projeto.
