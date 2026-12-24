# Relatório: carteiras informadas na Polymarket (D-025) — PARAR

**Data:** 2026-12-23. **Plano:** [carteiras informadas na Polymarket](../../plans/2026-12-23-polymarket-carteiras-informadas.md), com as Emendas 1–4, todas registradas antes da análise. **Script:** [`tools/polymarket/informed_wallets.py`](../../../tools/polymarket/informed_wallets.py), com 25 testes. Só leitura de dados públicos, R$ 0, sem conta, carteira, capital nem ordens.

## Veredito pré-registrado: **PARAR**

O seguidor que compra **5 minutos depois** das carteiras informadas ganhou em média **+4,5% por aposta**. O intervalo de 95% vai de **−4,9% a +14,9%** e inclui zero, o que pelo critério pré-registrado é PARAR. A amostra mínima foi atingida (733 entradas em 677 mercados, contra o mínimo de 300 em 100), então não é falta de dados: o sinal medido é pequeno demais para o ruído das apostas binárias.

## Coleta
- **Consultas:** 11.020 no total (15.000 de teto): 10.933 OK e 87 com 503 `request_timeout`, quase todas resolvidas na nova tentativa (Emenda 3). Nenhum 429.
  - A Etapa 0 usou outras 52 consultas, de uma pasta à parte.
- **Itens pulados como falhos (Emenda 3):** 3 mercados da formação, de 1.000, e 4 carteiras do histórico, de 1.000. Nenhum na fração *maker*, no seguidor ou nas carteiras novas.
- **Onde rodou:**
  - começou na OCI, em `~/polymarket-probe`, com o IP sem bloqueio;
  - na etapa de histórico, a OCI travou: ~950 MB de RAM, sem swap, e a montagem das candidatas usava memória demais. A instância foi reiniciada; a v5b e a v6 voltaram ativas sozinhas;
  - com a aprovação do fundador, os dados vieram íntegros para a máquina local (IPv4 distinto do da OCI), a montagem das candidatas passou a gastar menos memória (pico de 112 MB) e a coleta terminou aqui, com 3 *workers* e ≤ 2 consultas por segundo (Emenda 4). Com 5 *workers*, o 503 subia para ~4%.
- **Brutos:** fora do git (1,9 GB), com [`manifest.json`](2026-12-23-polymarket-carteiras/manifest.json) (SHA-256) e `analysis.json` versionados. O registro das consultas (`requests.jsonl`) e o `run.log` ficam só em disco, porque o `.gitignore` do projeto exclui `*.jsonl` e `*.log`.

## Universo e seleção
- **Mercados binários resolvidos em 0/1 com volume ≥ US$ 500 mil:** 6.427 na formação (fim em 2025) e 14.493 no teste (início em 2026 e fim até novembro). Ficaram de fora 2.402 "Up or Down" ou com menos de 24 h de vida.
- **Formação:**
  - 1.000 mercados sorteados;
  - carteiras em ≥ 5 deles viraram candidatas, e as 1.000 com mais custo receberam o histórico completo;
  - **851** passaram na recorrência (≥ 20 mercados e ≥ US$ 5 mil em 2025) e entraram no ranking por retorno de segurar até o fim, só entre 5¢ e 95¢.
- **Filtros, iguais nos dois grupos, com no máximo 300 carteiras verificadas por grupo:**

| | Informadas (do topo) | Controle (do meio) |
|---|---|---|
| Excluídas como *market maker* (> 50% *maker*) | **197** | **192** |
| Excluídas por apostar nos dois lados (> 30%) | 49 | 72 |
| Fração *maker* desconhecida | 6 | 0 |
| **Aprovadas** | **48** | **34** |
| Retorno de formação (mediana; faixa) | +13,1% (+5,8% a +66%) | −0,6% (−4,1% a +4,4%) |

**Achado lateral:** cerca de **2 em cada 3** carteiras do topo do ranking de 2025 operam sobretudo como *market maker*. Um "copie os melhores" ingênuo copiaria bots de liquidez.

## Resultado no teste (2026, fora da amostra)

| | Informadas | Controle |
|---|---|---|
| Entradas em mercados de teste | 4.697 | 3.085 |
| Prazo mediano até o fim do mercado | **5,5 h** | 2,6 h |
| Custo mediano por entrada | US$ 600 | US$ 305 |
| Segurar até o fim, **ao preço da carteira** (5¢–95¢) | +4,3% (IC −0,6% a +8,9%; 1º semestre +9,1%, 2º −6,4%) | +0,0% (IC −4,1% a +4,5%) |
| **Seguidor a +1 min** | +12,6% (IC −0,5% a +29,9%; um mercado = 50% do ganho) | −5,5% (IC −17,2% a +7,4%) |
| **Seguidor a +5 min (critério)** | **+4,5% (IC −4,9% a +14,9%)**; acerto 58%; semestres +1,2% / +11,6%; maior mercado = 39% do ganho | −7,9% (IC −19,8% a +4,3%) |
| Seguidor: OK / sem negócio em 60 min / além do teto | 733 / 42 / 25 (das 180 entradas cedo, 12 ficaram além do teto) | 366 / 27 / 7 |

**Critério pré-registrado contra o resultado:**
- amostra mínima: **sim**;
- média ≥ +5%: **não** (+4,5%);
- intervalo de 95% acima de zero: **não**;
- acima do controle: sim, na média;
- duas metades positivas: sim;
- nenhum mercado com mais de 25% do ganho: **não** (39%).

→ **PARAR**, porque o intervalo contém zero.

**Diagnósticos fora do pré-registro, só descritivos:**
- diferença informadas − controle a +5 min: **+12,4 pp**, com intervalo de 95% de **−3,2 a +28,0 pp** (*bootstrap* por mercado), também sem significância;
- mediana do retorno do seguidor: +9,4% nas informadas e +7,2% no controle; a média é puxada por poucas zebras baratas;
- sem o maior mercado (Packers × Bears): +2,7%;
- ~76% das entradas medidas são esportes, e ~59% delas em mercados com taxa (5% de alíquota aplicada).

**Carteiras novas (à parte, não decide):** de 3.294 compras ≥ US$ 10 mil vistas, 200 carteiras foram sorteadas. 44 apostas vieram de carteiras com até 7 dias de vida, com 59% de acerto. Sem o preço de entrada não dá para ler isso como vantagem, e nada indica um padrão de *insider*.

## Leitura
1. **Existe um traço de habilidade, pequeno e instável.** As informadas ficam acima do controle em todas as medidas, mas nenhuma diferença é significativa. O ganho ao próprio preço caiu de +9% no 1º semestre de 2026 para −6% no 2º.
2. **O efeito do atraso não foi demonstrado** (corrigido em 2026-12-24). A versão original dizia que "o atraso custa caro", comparando +12,6% a +1 min com +4,5% a +5 min. Com o preço do seguidor também travado em 5¢–95¢, a diferença quase some: +7,6% e +6,3%. Ver a [revisão](#revisão-offline-de-2026-12-24).
3. **O mesmo padrão das frentes anteriores:** onde há sinal, ele é pequeno, concentrado em poucos eventos e estatisticamente indistinguível de zero.
4. **O que fica de útil:** o método. Vale a separação de *market makers* por `taker_only`, e a armadilha `CLOSED` × `REDEEMABLE`: só as posições encerradas inflariam o acerto. Também fica o mapa: 2026 é dominado por esportes, com taxa de tomador.

## Limites
- O preço do seguidor é o primeiro BUY *taker* seguinte, sem medir profundidade; para entradas grandes o preço real seria pior. A média é por aposta, sem ponderar pelo tamanho.
- Os grupos ficaram menores que 100 (48 e 34) porque o teto de 300 verificações por grupo foi atingido; o filtro de *market maker* excluiu dois terços.
- A amostra de formação é de 1.000 mercados, não todos. As carteiras com mais de 5.000 posições por status ficaram de fora como prováveis bots.
- A taxa usa a alíquota conservadora de 5% e a fórmula atual; as taxas mudaram ao longo de 2026.
- A exclusão de "Up or Down" vale para qualquer título com essas palavras.
- O acesso à Polymarket a partir do Brasil não foi verificado.

## Revisão offline de 2026-12-24
Diagnóstico levantado pelo fundador e conferido só com os dados em disco, sem consulta nova. É posterior ao resultado e exploratório: **não muda o veredito pré-registrado**. Retornos líquidos de taxa, ao preço da carteira, salvo indicação.

**O salto a +1 min não é habilidade:**
- nas mesmas 747 entradas, o preço próprio rendeu +1,15% e o seguidor a +1 min, +12,6%;
- o preço do seguidor não tinha a trava de 5¢–95¢. Com ela: +7,6% a +1 min (IC −2,0% a +18,0%) e +6,3% a +5 min (IC −3,6% a +17,2%);
- em 56% das entradas o preço a +1 min é menor que o `avg_price`, que inclui compras posteriores a `first_entry_at`;
- com a trava, o seguidor supera o preço próprio em ~6 pp nas informadas e em ~7 pp no controle, o que aponta para a medida, não para a seleção.

**Esportes e não-esportes (2026):**

| | Informadas | Controle |
|---|---|---|
| Esportes | −0,5% | −4,0% |
| Não-esportes | +12,0% (n = 978) | +12,8% (n = 471) |
| Não-esportes, só `NO` | +2,7% (IC −5,2% a +10,2%) | +21,3% (IC +6,5% a +38,8%) |
| Não-esportes, sem tweets do Elon Musk | −0,7% | +13,1% |

- O ganho das informadas fora de esportes veio de `YES` em tweets, quase todo de uma carteira (119 entradas, média de +103%). De junho a novembro foram seis meses negativos.
- As entradas do controle fora de esportes vêm de 12 carteiras.

**Viés de `NO` (posições das ~1.000 carteiras do histórico, fora de esportes, mesmo peso por mercado):**

| Fim do mercado | `NO` | `NO` ponderado por US$ | `YES` |
|---|---|---|---|
| 2025, 1º semestre | −1,5% | −9,7% | −26,0% |
| 2025, 2º semestre | +5,5% | −2,9% | −37,8% |
| 2026, jan–mar | +21,1% | +9,2% | −14,9% |
| 2026, abr–jun | +5,3% | −3,5% | −27,6% |
| 2026, jul–nov | +4,1% | −5,5% | −33,5% |

A preço de tomador, 5 minutos após a primeira entrada amostrada do mercado, o `NO` deu +6,3% (IC −10,1% a +26,9%; 207 mercados). Há indício de `YES` caro, mas não de vantagem negociável no `NO`.

**Saída antecipada:** nas posições `CLOSED` das informadas, o realizado foi +18,1% do custo, contra +19,7% de segurar até o fim. A lista favorece vencedoras, então serve só para comparar as duas saídas entre si.

**Lacunas técnicas:**
- **Corte de 5.000 posições:** o histórico foi pedido sem data final, então a exclusão das 130 carteiras no teto dependeu também da atividade de 2026. É um vazamento leve do futuro no universo da formação.
- **Concentração:** as 10 carteiras mais ativas somam 66,5% das entradas das informadas e 86,5% das do controle. O *bootstrap* por mercado não captura essa dependência; reamostrando por carteira, o não-esportes das informadas vai de −7,4% a +38,7%.
- **Mercados longos:** o teste exigia início em 2026 e excluiu os abertos em 2025 e resolvidos em 2026. Eles não estão em disco.
- **Ponderação:** a formação pondera por dólar e o teste dá peso igual por aposta. Por dólar, em 2026: informadas +5,8% (IC −2,0% a +13,1%) e controle −3,9%.
- **Poder:** com desvio de ~1,4 por aposta, detectar 5% exige ~6.300 mercados independentes; as informadas tiveram 2.806.

## Encerramento
O fundador encerrou a frente em 2026-12-24 ([D-026](../../DECISIONS.md)), sem V2. A sugestão original de um *shadow* com o seguidor a +30 s foi **retirada**: ela se apoiava na leitura do atraso corrigida acima.
