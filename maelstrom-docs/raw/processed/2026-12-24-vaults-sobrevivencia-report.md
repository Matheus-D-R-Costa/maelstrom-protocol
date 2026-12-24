# Relatório: antecipar a quebra de *User Vaults* (D-027) — PARAR

**Data:** 2026-12-24. **Plano:** [sobrevivência de vaults](../../plans/2026-12-24-vaults-sobrevivencia.md), commitado com código e testes antes da execução (`d27631c`). **Scripts:** [`vault_survival.py`](../../../tools/hyperliquid/vault_survival.py) e [`makers_2026.py`](../../../tools/polymarket/makers_2026.py). Zero consultas, sem capital; v5b e v6 intocadas.

## Veredito pré-registrado: **PARAR**
O modelo de cinco sinais não bate a regra "queda da cota > 30%" e captura menos da metade das quebras.

| Critério (teste, 12 semanas) | Exigido | Obtido |
|---|---|---|
| Captura com 20% de alertas | ≥ 50% | **42,4%** |
| Ganho sobre a regra boba, mesmo número de alertas | ≥ 10 pp | **+2,3 pp** (IC 95% −11,3 a +15,4) |
| Antecedência mediana | ≥ 14 dias | 30 dias |

- **Amostra:** treino com 192 pares vault-corte (81 quebras, 37 vaults); teste com 899 pares, 167 vaults e 15 cortes, de jul/2025 em diante (132 quebras em 64 vaults).
- **Regra boba:** captura 44,7% com 225 alertas e 26% de precisão. O modelo, com os mesmos 225, captura 47,0%.
- **Falsos alarmes:** só 30% dos alertas do modelo (20% por corte) viram quebra em 12 semanas; a taxa de base é 14,7%.
- **Sensibilidade ao denominador da cota** (menor perda possível): 43,4% de captura e +2,3 pp. Também PARAR.

## O que explica
- **As quebras são reais:** em 129 de 132 pares, a perda foi de ao menos 20% do valor que havia no corte; a mediana é de 73%, ou US$ 219 mil.
- **Muitas vêm sem aviso:** 41 dos 132 pares estavam a menos de 10% do pico no corte. Entre os 76 que o modelo perdeu, 33 estavam nessa situação.
- **São bruscas:** o intervalo que cruza a linha dos 50% tem queda mediana de 67%.
- **Fluxo de saída não ajuda:** sozinho, captura 17%, menos que os 20% esperados do acaso. A volatilidade é o melhor sinal isolado (44,7%), e empata com a regra boba.

## Diagnósticos que não decidem
- **Janela de 4 semanas:** captura de 56,5% e +9,7 pp sobre a regra boba, com IC de −3,6 a +23,3 pp e antecedência de 15 dias. Fica abaixo do limite mesmo aqui, e escolher essa janela agora seria garimpo.
- **Esvaziamento por saques:** captura de 19,1%, igual ao acaso. Não é previsível com estes dados.

## Nota descritiva: *makers* da Polymarket em 2026
Sem veredito. `teto` usa só o PnL realizado; `piso` supõe perda total do custo nas perdedoras não resgatadas. Carteiras com ≥ 20 posições em 2026.

| | Topo de 2025 | Meio de 2025 |
|---|---|---|
| Carteiras (sem as 14 repetidas) | 183 | 178 |
| Sem posição nos mercados de 2026 | 43 | 37 |
| Medidas | 101 | 112 |
| Lucrativas (piso a teto) | 57% a 78% | 47% a 74% |
| PnL ÷ custo, mediana (piso a teto) | +0,8% a +5,5% | −1,0% a +2,8% |
| PnL ÷ custo, agregado (piso a teto) | +0,4% a +22,7% | −1,3% a +16,1% |
| Lucrativas nos dois semestres (piso a teto) | 17 a 39 de 60 | 24 a 41 de 70 |

- **Leitura:** a maioria do topo parece ter seguido no azul, mas sem estabilidade demonstrada. No piso, o topo ficou em zero no 2º semestre (−0,5% no agregado), e a vantagem sobre o meio é pequena.
- **Concentração:** cinco carteiras fazem 81% do PnL teto do topo.
- **Limites:** a faixa é larga porque a API não registra a perda nas posições não resgatadas. Faltam *rebates* e recompensas de liquidez. As carteiras acima de 5.000 posições, provavelmente os maiores *makers*, ficaram fora do ranking.

## Nota descritiva: cauda do HLP
106 pontos de 2023-05-10 a 2026-12-23, com intervalo mediano de **14 dias**.
- **Quedas:** a maior foi de **−5,9%** (out–nov/2023), com o HLP ainda pequeno. O −0,9% citado em D-023 vale só de abr/2024 em diante.
- **Pior intervalo recente:** semana até 2025-03-12, −0,9% ou −US$ 4,0 mi; recuperou em seis semanas.
- **Quando os vaults quebram, o HLP não sofreu:** dos vaults elegíveis em 1º de outubro de 2025, 33% quebraram em 4 semanas, e o HLP rendeu +9,5% no mês. A correlação mensal entre taxa de quebra e retorno do HLP é +0,48. É compatível com o HLP ganhar nas liquidações, mas são poucos meses e isso não foi testado.
- **Estresse:** ao ritmo dos últimos 12 meses (+10,0%), uma perda de 10% apagaria 13 meses de ganho, e uma de 20%, 28 meses.
- **Limite principal:** quedas dentro do intervalo não aparecem. A série não permite estimar o risco de cauda, só mostrar que ele ainda não se materializou nela.

## Limites do teste de vaults
- Dados semanais ou quinzenais, sem posições nem alavancagem. O resultado vale para estes sinais, não para dados em tempo real.
- Um mesmo vault aparece em vários cortes; por isso o IC reamostra vaults.
- No JSON, `quebras_distintas` conta a data em que a cota cruza 50% a partir de cada corte, então o mesmo colapso pode aparecer duas vezes. A contagem confiável é a de vaults: o modelo alertou para 34 dos 64, e a regra boba para 32. No bloco de esvaziamento, os campos de quebra e antecedência não se aplicam.
- Todos os vaults da coleta têm TVL ou |PnL| ≥ US$ 10 mil hoje, como em D-023.

## Consequência
A previsão de quebra por estes sinais para aqui, pelo critério. O que sobra da Frente B é a hipótese de **transparência**: cerca de 1 em 7 pares vault-corte com US$ 100 mil ou mais quebra em 12 semanas, e a lista pública favorece os sobreviventes (D-023). Se alguém paga por essa informação, ainda não foi testado. O fundador encerrou a previsão e a Frente B inteira em 2026-12-24, sem testar a demanda ([D-028](../../DECISIONS.md)).
