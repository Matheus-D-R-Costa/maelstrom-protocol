# LP só com SOL na Meteora: carteira ou regra? (D-044, Etapa 1) — VALE COLETAR, por pouco

**Data:** 2026-12-30. **Plano e regra:** [copiar ou regra própria](../../plans/2026-12-30-meteora-copia-ou-regra.md). **Script:** [`persist.py`](../../../tools/meteora/persist.py), sem mudança desde a publicação e rodado uma vez. **Resultado completo:** [`2026-12-30-meteora-persistencia.json`](2026-12-30-meteora-persistencia.json). **Consultas:** zero.

**Veredito pela regra: VALE COLETAR.** As carteiras que ganhavam continuaram melhores que as que perdiam, e a cópia ideal de 10% fica em +0,13%.

**Mesmo assim, o agente não recomenda a Etapa 2 como foi desenhada.** A conferência feita depois mostrou que **nem a cópia perfeita, sem atraso e sem diluição, passaria na régua dela**. A regra desta etapa foi leve demais nesse ponto. A decisão é do fundador.

## 1. As boas continuam boas? Há sinal
| Futuro | Ganhadoras | Perdedoras | Diferença (intervalo de 95%) |
|---|---|---|---|
| **11 a 21/12 (decide)** | +0,20% (87 carteiras) | −0,27% (60) | **+0,47%** (+0,02% a +1,01%) |
| Novembro (apoio) | +0,50% (72) | −0,26% (82) | +0,76% (+0,21% a +1,62%) |

- **Exigência de 80%:** atingida, com 93% das reamostragens.
- **Só as ganhadoras:** o intervalo de dezembro inclui zero (−0,05% a +0,49%). Está mais claro que as perdedoras seguem perdendo do que as ganhadoras seguem ganhando.
- **Histórico mais longo parece melhor:** com duração mediana de 30 minutos ou mais, as ganhadoras fizeram +0,47% em dezembro e +0,21% em novembro, com os dois intervalos acima de zero. É recorte informativo.
- **Carteiras rápidas, abaixo de 10 minutos:** +0,10% em dezembro.

## 2. A cópia cabe na margem? Quase nada
Posições de 20 SOL ou mais, 43 carteiras ganhadoras, sem atraso:

| Cópia | Líquido | Intervalo de 95% |
|---|---|---|
| 5% do depósito | +0,15% | −0,20% a +0,73% |
| **10% (regra)** | **+0,13%** | **−0,21% a +0,68%** |
| 25% | +0,01% | −0,29% a +0,48% |
| 10%, com rede de 0,005 SOL | +0,07% | −0,26% a +0,62% |
| 10%, posições de ≥ 10 SOL (72 carteiras) | +0,14% | −0,16% a +0,56% |

- **Folga para o atraso:** perder **10,6% das taxas** já zera o ganho.
- **Aceitar ≥ 10 SOL** aumenta a amostra de 43 para 72 carteiras, mas não melhora o resultado.

## 3. É a carteira ou a regra?
| Vantagem das ganhadoras | Dezembro | Novembro |
|---|---|---|
| Sem separar, nas posições com par de parâmetros | +0,48% | +0,71% |
| **Mesma profundidade, taxa e depósito** | +0,89% | +0,91% |
| Sem separar, nas posições com par de moeda e dia | +0,42% | +0,89% |
| **Mesma moeda no mesmo dia** | +0,20% | +0,44% |

- **Não vem de profundidade, taxa base e depósito.** Com parâmetros iguais, a vantagem não diminui.
- **Cerca de metade parece vir da escolha da moeda e do dia.** O intervalo do que sobra inclui zero nos dois períodos, então a divisão é incerta.
- **A comparação com tudo igual não serviu:** só 42% a 45% dos depósitos tinham par, e o resultado oscila demais.

**Robô por regra:** outubro e novembro escolheram faixa de menos de 15% em pools com taxa de 5% ou mais (+3,03%). Em dezembro, essa combinação rendeu **+1,43% (+0,37% a +3,61%)**, contra +0,39% da média geral.

É o achado mais curioso, mas **não cabe um Vault**:
- **Tamanho:** 147 posições e 0,3% dos depósitos. Projetado para todos os LPs, o ganho somado seria de cerca de 130 SOL por mês, antes de dividir com quem já está lá.
- **Concentração:** 37 carteiras; sem as 5 melhores, +0,19%. Só 35% das posições terminam no azul.
- **Escolha frágil:** a combinação tinha exatamente 30 carteiras, o mínimo exigido.

## Conferência feita depois do resultado
Não muda o veredito, mas pesa na recomendação. A conta refeita com código separado deu os mesmos números.

**A diferença entre ganhadoras e perdedoras resiste em parte:**
- Trocando a data do corte de 08 a 15/12, as ganhadoras ficam sempre na frente, mas a vantagem varia de +0,10% a +0,51%.
- Embaralhando os rótulos, uma diferença desse tamanho aparece por acaso em cerca de 3% das vezes.
- **Depende dos extremos:** sem as 5 melhores ganhadoras e as 5 piores perdedoras, a diferença some (−0,05%).

**A cópia não resiste:**

| Teste | Líquido |
|---|---|
| Só a divisão que decide (27 carteiras) | **−0,07%** |
| Só novembro (22 carteiras, período já visto) | +0,51% |
| Sem a melhor carteira | −0,04% |
| Sem as 5 melhores | −0,15% |
| **Sem diluição e sem atraso** | +0,25% (−0,12% a +0,88%) |
| **Idem, sem as 5 melhores** | **−0,09%** |

A régua da Etapa 2 exige intervalo acima de zero **e** ganho sem as 5 melhores carteiras. A cópia ideal falha nas duas, antes de qualquer atraso. Os dados de dezembro seriam em parte outros, mas com amostra parecida ou menor.

**Tamanho do negócio:** copiar 10% de todas as ganhadoras desse perfil daria cerca de 76 SOL por mês na conta da regra, sem atraso, em cerca de 12 mil posições. É ordem de grandeza, com ganho cujo intervalo inclui zero.

## Recomendação do agente
1. **Não fazer a Etapa 2 como está.** O desfecho mais provável é INCONCLUSIVO ou PARAR.
2. **Não perseguir a faixa curta com taxa de 5% ou mais como Vault:** o mercado é pequeno demais.
3. **Se a frente continuar,** a pergunta que sobra é se a escolha da moeda pode virar regra, com idade, volume e preço antes da entrada. É uma hipótese nova, com risco alto de achar padrão por acaso; exigiria outro plano e teste em dados a partir de 22/12.

## Limites
- São as mesmas posições das D-041 a D-043, e novembro já tinha sido visto em parte.
- Várias comparações foram feitas; algumas podem parecer boas por acaso.
- A cópia ideal ignora atraso, transações recusadas e reação das carteiras copiadas.
