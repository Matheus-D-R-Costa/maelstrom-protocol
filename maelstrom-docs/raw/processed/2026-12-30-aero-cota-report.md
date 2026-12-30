# Aero: cota do Beefy e pool inteiro contra segurar — resultado (D-055)

**Data:** 2026-12-30. **Plano:** [regra publicada antes da coleta](../../plans/2026-12-30-aero-cota-e-pool.md). **Período:** 02/11 a 28/12/2026, 8 semanas.

## Veredito

| Grupo | Veredito |
|---|---|
| Ações tokenizadas | **INCONCLUSIVO** |
| Criptos | **INCONCLUSIVO** |

**Nenhum grupo mostrou ganho.** A cota líquida ficou abaixo de segurar os tokens nos dois, mas a margem de erro é larga demais para dar PARAR.

## Medida 1: a cota do Beefy
Em % por 30 dias, contra segurar os mesmos tokens. Entre parênteses, o intervalo de 97,5%.

| | Ações | Criptos |
|---|---:|---:|
| **Cota líquida** (o que se recebeu) | **−1,5%** (−5,7 a +2,7) | **−0,8%** (−3,5 a +1,9) |
| Cota com a taxa devolvida, por cima | +4,7% (−5,3 a +14,7) | +1,3% (−1,2 a +3,8) |
| Líquida, ponderada por dinheiro | −1,9% | −1,5% |
| Líquida, sem os 3 melhores vaults | −2,4% | −1,3% |
| Em dólar, com a variação dos tokens | −3,8% | −17,8% |
| Vaults com média líquida positiva | 7 de 21 | 11 de 24 |
| Dinheiro somado, média das semanas | US$ 1,0 milhão | US$ 0,7 milhão |

- **SEGUE não passou em nenhuma das condições,** nos dois grupos.
- **PARAR não saiu** porque o intervalo com a taxa devolvida passa de 1%. **Usar a cota líquida não mudaria isso:** ela também chega a +2,7% e +1,9%.
- **A devolução da taxa está exagerada, sobretudo nas ações.** Ela supõe a posição sempre na faixa e 18,1% de taxa. Num vault pequeno (WETH/METAc), devolveu 77 pontos por mês, o que não é plausível. Não leia os +4,7% como ganho do motor.

## Medida 2: o pool inteiro
Receita dividida pela perda contra segurar. Acima de 1, cobre.

| | Ações | Criptos |
|---|---:|---:|
| **AERO** (regra) | 8,1 (−9,6 a 25,9) | 50,6 (−96,9 a 198,2) |
| **Taxas** (regra) | **0,69 (0,42 a 0,96)** | 0,000002, distorcido |
| Taxas, sem o par AERO antigo × novo | igual | 1,09 (0,90 a 1,28) |
| AERO, sem os 3 pools que mais recebem | 1,10 (0,74 a 1,46) | 1,95 (0,43 a 3,46) |
| AERO/perda, mediana por pool e semana | 1,13 | 1,13 |
| Taxas/perda, mediana por pool e semana | 0,66 | 1,04 |

As duas primeiras linhas são a regra publicada. **O resto é exploratório, escolhido depois de ver o resultado, e não muda o veredito.**

- **Nas ações, as taxas sozinhas não cobrem a perda.** O intervalo inteiro fica abaixo de 1. O motor ali depende do AERO.
- **A média do AERO não representa o pool típico.** Um pool concentra 79% do AERO medido nas ações (HOODc) e outro, 91% nas criptos (GEN). O peso é por liquidez, e o prêmio por unidade varia demais.
- **No caso típico, o AERO cobre a perda por pouco,** antes de gás, trocas e tempo fora da faixa. É uma explicação possível para a cota terminar perto de zero ou abaixo; este teste não a prova.

## Problemas encontrados
1. **O par AERO antigo × AERO novo estragou a soma das criptos.** O preço dele foi a um valor extremo na sexta semana e dominou toda a perda. Era um par de dois tokens quase iguais, que não devia contar como volátil. **O veredito não muda sem ele.**
2. **O pool vazio na mediana do AERO não decidiu nada.** O veredito é o mesmo com o menor preço, com o maior e no [diagnóstico registrado antes da coleta](2026-12-30-aero-cota/diagnostico-sem-pool-vazio.json).
3. **Amostra menor que a lista.** Dos 81 vaults voláteis, 79 puderam ser classificados e 45 entraram em alguma semana. Os outros eram pequenos demais ou ainda não existiam. As linhas são 310 vault-semanas, com zero falhas.

## Conferência
- **Consultas:** 1.350 de 2.500 (75 na Etapa 0 e 1.275 na coleta), todas com resposta 200. Nenhum bloqueio.
- **Conta independente:** refiz preços, cotas, taxa devolvida, perdas, receitas e intervalos em outro código. **Zero divergências** nos três preços do AERO. A leitura dos dados brutos é a mesma nas duas contas; ela foi testada à parte pelo resgate simulado, 10 de 10.
- **Dados:** [`report.json`](2026-12-30-aero-cota/report.json), [`precision.json`](2026-12-30-aero-cota/precision.json), [`exploratorio.json`](2026-12-30-aero-cota/exploratorio.json). Os brutos ficam só no computador.
- D-050, v5b, v6 e gravador intocados.

## O que isso diz sobre o nosso Vault
- **Não há evidência de lucro** num gestor automático desse tipo na Aero. Isso também **não prova** que ele perde.
- **Esperar poucas semanas não resolve.** Por alto, para a margem cair a 1 ponto, seriam vários meses nas criptos e mais de um ano nas ações.
- **O tamanho preocupa.** Os vaults medidos somam cerca de US$ 1,7 milhão. Nossa conta pede US$ 10 milhões, que ainda dividiriam o mesmo AERO.
- **É um gestor só.** Outro desenho poderia ir melhor ou pior.

**Recomendação:** não construir nada na Aero com esta evidência e encerrar a frente por falta de sinal, não por prova de perda. A decisão é do fundador.
