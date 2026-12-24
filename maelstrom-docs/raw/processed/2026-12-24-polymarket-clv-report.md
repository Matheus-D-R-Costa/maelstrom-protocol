# Relatório: CLV de especialistas na Polymarket (D-035) — PARAR

**Data:** 2026-12-24. **Plano:** [CLV de especialistas na Polymarket](../../plans/2026-12-24-polymarket-clv.md). **Script:** [`clv.py`](../../../tools/polymarket/clv.py), com 10 testes, publicado antes da execução (*commit* `6912002`). **Resultado bruto:** [`result.json`](2026-12-24-polymarket-clv/result.json). Execução única, zero consultas de API.

## Veredito pré-registrado: **PARAR**
Quem seguiu as carteiras escolhidas, entrando 5 minutos depois, perdeu em média **1,41¢ por cota** depois dos custos (IC 95% −1,65¢ a −1,19¢). O preço quase não andou a favor: **+0,06¢** antes dos custos (IC −0,20¢ a +0,28¢).

| Critério | Resultado |
|---|---|
| Amostra: 150 entradas, 100 lados, 60 horários | **atingida:** 541, 186 e 96 (121 carteiras) |
| Líquido médio ≥ +0,5¢, intervalo acima de zero | **não:** −1,41¢ |
| Melhor que 95% dos grupos sorteados | **não:** 73% dos sorteios foram iguais ou melhores (média −1,34¢) |
| Duas metades positivas | **não:** −1,45¢ e −1,34¢ |
| Nenhum horário com mais de 25% do ganho | não se aplica: não houve ganho |

As duas condições de PARAR valeram: média ≤ 0 e não superior aos sorteados.

## Por que falhou
1. **O passado não separou as carteiras.** Entre as 2.132 elegíveis, em janeiro–maio, a diferença entre carteiras não passou do que o acaso produz: a variância estimada entre elas foi negativa. O plano previa `k = 50` nesse caso.
2. **O ganho da seleção sumiu.** O grupo escolhido tinha +0,52¢ brutos em janeiro–maio, período usado para escolhê-lo, e +0,06¢ em junho–novembro.
3. **Não foi falta de precisão.** O topo do intervalo bruto, +0,28¢, é bem menor que o custo médio de 1,47¢. Também é menor que os 0,5¢ de meio *spread*, então nem taxa zero salvaria.

## Diagnósticos, sem efeito no veredito

| Leitura | CLV bruto | CLV líquido |
|---|---|---|
| Apostas de US$ 5 a 100 | +0,12¢ (−0,20 a +0,43) | −1,32¢ |
| Apostas de US$ 100 ou mais | +0,11¢ (−0,22 a +0,47) | −1,33¢ |
| Todas as elegíveis | +0,13¢ (−0,07 a +0,32) | −1,37¢ |
| Seguidor a +1 min | +0,13¢ (−0,15 a +0,40) | −1,32¢ |
| Folga de 2 h | +0,11¢ (−0,21 a +0,37) | −1,37¢ |
| Nunca compra dos dois lados | +0,06¢ (−0,22 a +0,27) | −1,41¢ |
| Sem as carteiras de D-025 | +0,07¢ (−0,18 a +0,30) | −1,40¢ |
| Futebol | +0,21¢ (−0,18 a +0,49) | −1,14¢ |
| Outros esportes | −0,12¢ (−0,44 a +0,19) | −1,71¢ |
| Seleção pelo preço de entrada | +0,23¢ (−0,12 a +0,60) | −1,23¢ |
| Fora de jogos, +1 h | −0,32¢ (−1,54 a +0,89) | −1,89¢ |
| Fora de jogos, +6 h | −1,26¢ (−3,49 a +0,90) | −2,40¢ |

- **Especialistas pequenos (hipótese 7):** sem diferença para os grandes; o intervalo da diferença líquida vai de −0,35¢ a +0,38¢.
- **Cotar como *maker* (hipótese 6):** o intervalo bruto contém zero, então não há evidência, pela regra registrada. O teto otimista seria de 0,28¢, sem contar fila e seleção adversa.
- **Fluxo agregado (hipótese 5):** correlação de 0,13 com o movimento da última hora em 136 mercados, compatível com acaso.
- **Auto-impacto:** pequeno. O preço andou só 0,05¢ entre a entrada e o seguidor, então a chegada atrasada não explica o resultado.

## Limites
- Mede compras *taker* visíveis em jogos, até uma hora antes do início. Não mede apostas ao vivo, vendas nem ordens *maker*.
- Os mercados vieram das entradas de D-025, não de sorteio.
- Não prova que nenhuma carteira tem habilidade. Mostra que o histórico de cinco meses não a identifica de forma útil para um seguidor.
- A alíquota de 5% não foi conferida em fonte externa nesta rodada; a conclusão não depende dela.

## Encerramento
Pelo combinado com o fundador em [D-035](../../DECISIONS.md), a tese de índice de especialistas na Polymarket está encerrada de vez. v5b e v6 seguem intocadas.
