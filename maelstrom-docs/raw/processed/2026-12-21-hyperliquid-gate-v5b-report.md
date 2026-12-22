# Gate v5b — relatório da varredura completa

**Data:** 2026-12-21. **Protocolo:** [Gate v5b — persistência da seleção](../../plans/2026-12-21-hyperliquid-gate-v5b.md); fase 2 autorizada pelo fundador nesta data. **Veredito pré-registrado: INCONCLUSIVO.** Nenhum capital, ordem ou serviço; os *shadows* v4 e v5b não foram tocados.

## Execução
- Script `tools/hyperliquid/gate_v5b.py` (12 testes; suíte de `tools/hyperliquid` com 86 testes passando).
- Máquina local; IPv4 de saída reconferido como diferente do da OCI antes de cada fase; sem rota IPv6.
- Fase 1 (piloto): 100 chamadas, 15:55–15:59 UTC. Fase 2: **1.870** chamadas, 16:01:50–17:23:40 UTC. Total **1.970** chamadas `portfolio`, todas **HTTP 200**, nenhum 429, nenhuma parada.
- Peso: 41.370 estimado (21 por chamada), abaixo dos tetos reservados (3.000 + 56.100); pico de **483** em qualquer janela de 60 s (teto 600).
- Todas as 1.970 contas têm `perpAllTime`. Dados em [portfolio-perp.json.gz](2026-12-21-hyperliquid-gate-v5b/portfolio-perp.json.gz), chamadas em [requests.json](2026-12-21-hyperliquid-gate-v5b/requests.json) e saída da análise em [analysis-full.json](2026-12-21-hyperliquid-gate-v5b/analysis-full.json).

## Resultado pré-registrado
Métrica: mediana, por conta, do retorno mensal perp nos 3 meses seguintes ao corte (mesma convenção de `monthly_returns` da v5b).

| Corte | A (aprovados) | B (reprovados elegíveis) | Mediana A | Mediana B | A − B |
|---|---|---|---|---|---|
| 2026-02 → mar–mai | 58 de 59 | 266 de 291 | +2,51% | 0,00% | **+2,51 p.p.** |
| 2026-05 → jun–ago | 71 de 76 | 342 de 413 | +5,58% | +3,21% | **+2,38 p.p.** |
| 2026-08 → set–nov | 76 de 83 | 448 de 521 | +6,06% | +10,09% | **−4,03 p.p.** |

("58 de 59" = contas com pelo menos um mês futuro válido sobre o total do grupo.)

- Os 3 cortes foram válidos (≥ 30 em A e B), mais do que o piloto projetava (20 / 39 / 118).
- Diferença agregada (média das 3): **+0,29 p.p. por mês**; teste de permutação unilateral, 10.000 permutações dentro de cada corte: **p = 0,54**.
- 2 de 3 cortes positivos; diferença agregada > 0 mas p ≥ 0,05 → nem PASSAR nem PARAR → **INCONCLUSIVO**.

## Diagnósticos (não decidem o veredito)
| Corte | Mediana top 10 (C) | Mediana 10 sorteados de A (D) | Spearman escore × futuro em A | Sensibilidade A / B (sem piso de saldo) | % de contas positivas A / B |
|---|---|---|---|---|---|
| 2026-02 | +7,29% | −0,00% | +0,02 | +3,6% / 0,0% | 60% / 49% |
| 2026-05 | +8,47% | −4,40% | +0,10 | +15,8% / +0,1% | 63% / 58% |
| 2026-08 | +3,63% | −0,23% | −0,11 | +9,4% / +23,4% | 68% / 61% |

- **Ranking:** a correlação entre `consistency_score` e resultado futuro dentro dos aprovados fica em torno de zero (+0,02, +0,10, −0,11). O top 10 ficou acima dos 10 sorteados nos três cortes, mas são 10 contas por grupo; com a correlação nula no grupo inteiro, isso é compatível com acaso.
- **Fração positiva:** aprovados tiveram mais contas com mediana futura positiva que os reprovados nos três cortes (+5 a +11 p.p.). É um diagnóstico, não o critério pré-registrado.
- **Contas paradas:** poucos reprovados tiveram mediana futura exatamente zero (13, 5 e 5); não explicam o resultado.
- **Choques comuns:** entre os 83 aprovados no corte de 2026-08, a fração de contas negativas por mês ficou entre 13% e 41% de jun/2025 a nov/2026; não houve mês em que quase todas perdessem neste grupo. Os meses até ago/2026 são os da própria seleção e por construção tendem a ser melhores; nos três meses futuros, 41%, 30% e 37% ficaram negativas.

## Leitura
- A regra de consistência da v5b **não mostrou vantagem confiável** sobre as contas que ela reprova: a vantagem dos dois primeiros cortes some no terceiro e o conjunto é indistinguível de acaso (p = 0,54).
- O ranking por escore **não previu** o resultado futuro dentro dos aprovados.
- Isso **não prova** que a seleção é inútil: o teste cobre só a parte de consistência, um único ano e um universo de sobreviventes. Também não mede copiabilidade.
- Medianas absolutas positivas nos dois grupos são esperadas pelo viés de sobrevivência do universo (contas do leaderboard atual com `allTime` ≥ US$ 50 mil) e não indicam lucro disponível a um seguidor.

## Limitações
- Universo pré-filtrado com dados de 2026-12, que incluem os meses testados; contas que quebraram e saíram do leaderboard estão ausentes.
- Só a consistência é testada; filtros de copiabilidade e guarda em tempo real ficam fora.
- Três janelas em 2026, um único regime de mercado; janelas de 3 meses com amostras de 58 a 76 aprovados.
- Sem correção para dependência entre contas no mesmo mês (choques comuns), além da permutação dentro de cada corte.

## Extensão — reseleção mensal (2026-12-21)
Desenho registrado no [protocolo](../../plans/2026-12-21-hyperliquid-gate-v5b.md) antes de rodar; sem nenhuma consulta nova (cache das 1.970 contas). Saída em [analysis-monthly.json](2026-12-21-hyperliquid-gate-v5b/analysis-monthly.json).

| Corte → mês seguinte | A | B | Mediana A | Mediana B | A − B | Spearman escore × mês seguinte |
|---|---|---|---|---|---|---|
| jan → fev | 56 | 220 | +7,20% | +1,52% | +5,68 p.p. | −0,15 |
| fev → mar | 54 | 246 | +0,09% | 0,00% | +0,09 p.p. | −0,19 |
| mar → abr | 58 | 290 | +4,61% | +0,10% | +4,51 p.p. | −0,04 |
| abr → mai | 67 | 305 | +2,19% | +0,51% | +1,68 p.p. | +0,10 |
| mai → jun | 63 | 305 | +15,22% | +3,80% | +11,42 p.p. | +0,15 |
| jun → jul | 69 | 312 | +3,31% | +2,65% | +0,66 p.p. | +0,04 |
| jul → ago | 83 | 345 | **−21,31%** | +9,81% | **−31,12 p.p.** | −0,02 |
| ago → set | 69 | 397 | +2,76% | +2,61% | +0,15 p.p. | +0,02 |
| set → out | 72 | 425 | +9,41% | +5,84% | +3,56 p.p. | −0,04 |
| out → nov | 73 | 457 | +4,90% | +18,75% | −13,85 p.p. | −0,09 |

- 10 cortes válidos; **8 de 10 positivos**, mas diferença agregada (média) **−1,72 p.p.**, p unilateral = 0,90. Pela regra pré-registrada (agregada ≤ 0): **PARAR**.
- Diagnósticos fora da regra: a mediana das 10 diferenças é +1,17 p.p.; o teste do sinal para 8 de 10 dá p ≈ 0,055. Em 8 meses os aprovados ficam levemente à frente; em 2 meses ficam muito atrás.
- **Agosto/2026:** 60% dos aprovados no corte de julho perderam (PnL mediano −US$ 20,7 mil), contra 41% dos reprovados. É um choque comum concentrado nos aprovados, não um artefato de cálculo.
- Os retornos mensais são muito dispersos (decis de −186% a +131% em agosto), porque PnL perp sobre saldo médio de contas alavancadas passa de ±100%.
- O escore continua sem poder preditivo no mês seguinte (Spearman entre −0,19 e +0,15).

**Leitura:** reaplicar a regra todo mês não criou vantagem; o padrão é "um pouco melhor na maioria dos meses, muito pior em alguns", o que para um seguidor significa risco de cauda. O teste não é independente do teste principal (mesmos meses, vistos de forma agregada).

## Extensão — mercado ou habilidade (2026-12-21)
Desenho registrado no [protocolo](../../plans/2026-12-21-hyperliquid-gate-v5b.md) antes de rodar. 1 consulta `candleSnapshot` (BTC, velas diárias de 2024-01-01 a 2026-11-30, HTTP 200, 1.066 velas), desta máquina, com IP reconferido. Saídas em [btc-candles-1d.json](2026-12-21-hyperliquid-gate-v5b/btc-candles-1d.json) e [analysis-market-beta.json](2026-12-21-hyperliquid-gate-v5b/analysis-market-beta.json); script `tools/hyperliquid/market_beta.py` (4 testes).

| Grupo (≥ 12 meses) | Contas | Beta mediano ao BTC | R² mediano | Alfa mediano por mês | Alfa com t > 2 | Alfa com t < −2 |
|---|---|---|---|---|---|---|
| Aprovadas na consistência (nov/2026) | 93 | −0,29 | 0,07 | +15,3% | 39,8% | 0,0% |
| Principal da v5b | 10 | −0,26 | 0,03 | +12,3% | 40,0% | 0,0% |
| Demais elegíveis | 633 | +0,07 | 0,13 | +1,5% | 4,4% | 2,7% |

- **A hipótese "consistentes = só comprados no mercado" não se sustenta.** O BTC explica em mediana 7% da variação mensal das aprovadas, e o beta é levemente **negativo**.
- A mediana mensal das aprovadas anda **contra** o BTC (Spearman −0,67 de 2025-01 a 2026-11). Nov/2026: BTC −23,1%, mediana das aprovadas +64,4%.
- **Agosto/2026 fica explicado:** o BTC subiu 25,0%, e os aprovados no corte de julho, inclinados para venda, perderam juntos (60% negativos). É risco comum de direção, não um choque aleatório.
- **O alfa alto das aprovadas é circular.** A regra de consistência escolhe exatamente quem teve mediana positiva e pouca variação nesses mesmos meses, o que produz t alto por construção. Não é evidência de habilidade.
- Nas demais elegíveis, 4,4% têm alfa com t > 2 e 2,7% t < −2, perto do esperado por acaso (~2,5% de cada lado), com leve excesso positivo inflado pelo viés de sobrevivência.

**Leitura:** o que as contas consistentes ganham não é acompanhar o BTC; se há algo a selecionar, está em outra fonte (altcoins, HYPE, funding, timing). Para quem copia, a inclinação comum para venda é um risco concentrado: uma alta forte do mercado atinge muitos titulares ao mesmo tempo.

## Diagnóstico — o leaderboard guarda contas que quebraram (2026-12-21)
Pedido do fundador. 1 download do leaderboard público (HTTP 200, 48.354 linhas), desta máquina, com IP reconferido; linhas salvas em [leaderboard-2026-12-21.json.gz](2026-12-21-hyperliquid-gate-v5b/leaderboard-2026-12-21.json.gz).
- 22.297 contas (46%) têm saldo < US$ 1 mil e nenhum volume no último mês, todas com volume histórico ≥ US$ 10 mi. Dessas, 6.093 acumulam prejuízo ≤ −US$ 50 mil e 1.084 ≤ −US$ 500 mil.
- No total, 27.024 linhas (56%) têm lucro acumulado negativo.
- **Consequência:** o viés de sobrevivência dos testes de hoje veio do **nosso** filtro de saldo atual (US$ 25 mil–5 mi), não da fonte. Um universo "como era na data", montado a partir do leaderboard completo com o saldo histórico de cada conta, recupera boa parte das contas que quebraram. Contas eventualmente removidas do leaderboard continuam invisíveis; não se sabe se isso acontece.

## Extensão — camada 1: pré-filtro de PnL (2026-12-21)
Desenho registrado no [protocolo](../../plans/2026-12-21-hyperliquid-gate-v5b.md) antes da coleta. Universo: 4.827 contas do filtro de tamanho e atividade do leaderboard de 2026-12-21. Coleta desta máquina: 2.906 consultas `portfolio`, todas HTTP 200, de 17:37 a 19:44 UTC, pico de 483 de peso por minuto (1.921 contas reaproveitadas do cache). Saída em [analysis-layer1.json](2026-12-21-hyperliquid-gate-v5b/analysis-layer1.json).

**Grupos:** P = PnL perp acumulado no fim do mês de corte ≥ US$ 50 mil (sem olhar o futuro); N = demais elegíveis com ≥ 3 meses.

| Corte | P (com futuro) | N (com futuro) | Mediana P | Mediana N | P − N |
|---|---|---|---|---|---|
| 2026-02 → mar–mai | 434 | 933 | +0,37% | +0,26% | +0,11 p.p. |
| 2026-05 → jun–ago | 510 | 1.012 | +4,92% | +3,22% | +1,70 p.p. |
| 2026-08 → set–nov | 669 | 1.199 | +2,28% | −0,56% | +2,84 p.p. |

- Diferença agregada **+1,55 p.p. por mês**, p unilateral = **0,014**, 3 de 3 cortes positivos → **PASSAR** pela regra pré-registrada. É o primeiro veredito positivo do Gate v5b.
- **Controle de tamanho (diagnóstico acrescentado depois do desenho):** P tem contas maiores e mais antigas (saldo mediano no corte de US$ 170 / 126 / 72 mil contra 27 / 27 / 17 mil; 11–12 meses de histórico contra 7–8). Restringindo os dois grupos à faixa de saldo de US$ 50 mil a 500 mil no corte, P continua à frente nos três cortes (+0,37% × 0,00%; +4,55% × +1,35%; +2,99% × 0,00%).
- **Contaminação do filtro de hoje (diagnóstico):** usando o `allTime` ≥ US$ 50 mil de dezembro, que olha o futuro, a diferença salta para +6,7 p.p. por mês (p < 0,001). Cerca de três quartos da vantagem aparente do filtro usado na v5b vinham de saber o futuro; a parte sem olhar o futuro é bem menor, mas existe.
- **Limitação principal:** o universo ainda é o de saldo **atual** (viés de sobrevivência nos dois grupos). O teste do universo "como era na data", em coleta na OCI, repete esta comparação contando quem quebrou.

**Leitura:** ter acumulado lucro relevante em perps é, nestes dados, um sinal fraco mas consistente de resultado futuro melhor, ao contrário da consistência mensal e do ranking. É compatível com a hipótese de que filtros simples ajudam mais a evitar perdedores do que a escolher vencedores. Pela regra decidida antes no [plano da v6](../../plans/2026-12-21-hyperliquid-v6-indice-amplo.md), o sorteio da v6 passa a usar só contas com `allTime` ≥ US$ 50 mil no congelamento, salvo se o teste "como era na data" contradisser.

## Extensão — universo "como era na data" (2026-12-21)
Desenho registrado no [protocolo](../../plans/2026-12-21-hyperliquid-gate-v5b.md) antes da coleta. Amostra de 5.000 endereços do leaderboard completo (semente `20261221`); 4.619 consultas `portfolio` feitas da OCI, todas HTTP 200, de 18:50 a 22:26 UTC (381 vieram do cache). Saída em [analysis-pit.json](2026-12-21-hyperliquid-gate-v5b/analysis-pit.json). Elegibilidade pelo saldo **no mês de corte**; quebra conta como perda de até −100%. A métrica é a variação acumulada em **3 meses** (não mensal), por isso os números não se comparam diretamente aos das seções anteriores.

**Todas as elegíveis (o "trader qualquer" antes de custos):**

| Corte | Elegíveis | Mediana 3 meses (IC 95%) | Média | Perda total | Positivas | Mortas no fim | Quebraram | Sacaram |
|---|---|---|---|---|---|---|---|---|
| 2026-02 | 394 | −0,3% (−1,9% a 0,0%) | −0,7% | 7% | 39% | 58% | 61 (15%) | 166 (42%) |
| 2026-05 | 438 | 0,0% (0,0% a +0,9%) | +16% | 13% | 47% | 55% | 75 (17%) | 165 (38%) |
| 2026-08 | 354 | −5,0% (−15% a −0,1%) | +20% | 20% | 38% | 44% | 58 (16%) | 97 (27%) |

**Camada 1 (P = PnL perp acumulado no corte ≥ US$ 50 mil × N = demais):**

| Corte | n P / N | Mediana P | Mediana N | P − N | Quebraram P / N |
|---|---|---|---|---|---|
| 2026-02 | 130 / 264 | −0,7% | −0,1% | −0,6 p.p. | 12% / 17% |
| 2026-05 | 123 / 315 | +5,8% | 0,0% | +5,8 p.p. | 13% / 19% |
| 2026-08 | 138 / 216 | −1,8% | −7,7% | +5,9 p.p. | 14% / 18% |

- **Camada 1: INCONCLUSIVO** pela regra pré-registrada: diferença agregada +3,7 p.p. em 3 meses, p unilateral = **0,060** (o corte é 0,05), 2 de 3 cortes positivos. A direção confirma o teste anterior; a força não chega ao limiar.
- **Consistência: INCONCLUSIVO por falta de dados.** Os aprovados na regra da v5b eram só 10 / 16 / 18 por corte, abaixo do mínimo de 30. Medianas descritivas: −4% × 0%, +24% × 0%, +8% × −0,7%. A amostra de 10% do leaderboard é pequena demais para esse teste.
- **Quebrou ou sacou (diagnóstico acrescentado depois do desenho):** "morta" = saldo < US$ 1 mil em 2026-12-21 (o protocolo dizia fim de novembro; usou-se o último ponto disponível). Quebrou = PnL perp desde o corte ≤ −50% do saldo do corte; o resto sacou. Cerca de um terço das mortas quebrou; dois terços saíram sem perda grande. Contas P quebraram menos que N nos três cortes (12–14% × 17–19%).
- **Médias muito acima das medianas:** poucas contas com ganhos enormes puxam a média; a conta típica fica perto de zero ou negativa.
- **Sensibilidade da média (pedido do fundador em 2026-12-22, depois do desenho):** a métrica limita a perda a −100% mas deixa o ganho ilimitado, dividido pelo saldo do corte. Depósitos feitos depois do corte e contas pequenas com alavancagem alta inflam a média, e um seguidor que copia proporcionalmente ao saldo não pega essa carona.

  | Corte | Média | Média com ganho limitado a +100% | Saldo > 3× o do corte no fim | Média sem essas contas |
  |---|---|---|---|---|
  | 2026-02 | −0,7% | −4,9% | 2,8% | −4,4% |
  | 2026-05 | +16,0% | −1,3% | 2,5% | +14,5% |
  | 2026-08 | +20,4% | −12,6% | 3,7% | +1,0% |

  Com o ganho limitado a +100%, a média fica **negativa nos três cortes**: os "+16%" e "+20%" vêm de poucas contas que mais que dobraram, não de retorno típico capturável. Os depósitos explicam parte disso em ago, mas pouco em mai, onde a média continua alta sem as contas que triplicaram o saldo. **Leitura correta: a média não é retorno capturável; a mediana e a média limitada são as referências.**

**Leitura:**
- Copiar um trader elegível **qualquer**, no universo honesto, dá mediana perto de zero ou negativa em 3 meses, antes de custos, e cerca de 1 em 6 quebra. Um índice amplo sem filtro não tem retorno típico a colher; a média positiva depende de poucos vencedores.
- O pré-filtro de US$ 50 mil continua apontando na direção certa e reduz quebras, mas a vantagem sem viés de sobrevivência é mais fraca do que no teste anterior e não atinge a significância pré-registrada.
- **Divergência sem decisão aplicável:** o [plano da v6](../../plans/2026-12-21-hyperliquid-v6-indice-amplo.md) aplica o filtro "a confirmar pelo teste como era na data", mas não definiu o que fazer com INCONCLUSIVO. Fica para o fundador decidir.
