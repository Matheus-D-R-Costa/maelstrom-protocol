# Momentum lento S1/S2 — relatório do teste final offline (Hyperliquid)

**Veredito: PARAR. A frente de momentum fica encerrada**, conforme [D-018](../../DECISIONS.md). Nenhuma das duas variantes chegou perto dos pisos. No custo base, S1 deu +5,4% a.a. com Sharpe 0,32 e S2 +6,2% a.a. com Sharpe 0,35. Mesmo no custo maker, S1 deu +11,3% e S2 +12,2%, com Sharpe ≤ 0,52. O plano foi pré-registrado antes da simulação: [momentum lento](../../plans/2026-12-23-hyperliquid-momentum-lento.md). Papel, R$ 0, sem capital nem ordens; v5b e v6 não foram tocadas.

## Execução
- **Zero consultas à API.** Antes de rodar, os 355 arquivos brutos em disco (235 velas e 120 *funding*) foram conferidos contra o `manifest.json` do [teste fora da amostra](2026-12-22-hyperliquid-momentum-oos-report.md): nenhuma diferença de SHA-256.
- Script `tools/hyperliquid/momentum_slow.py`, commitado com testes antes da execução. Ele reusa a simulação de `tools/hyperliquid/momentum.py`, que passou a aceitar escolha de carteira e ritmo como parâmetros. Refeitas as análises anteriores (192 dias e fora da amostra), os arquivos de resultado ficaram idênticos byte a byte.
- Avaliação de 2023-01-31 a 2026-12-21, **1.420 dias**. Primeiro dia com 30 dias de histórico, 10 moedas no Top 10 e 20 no Top 20. Resultado bruto em [`analysis.json`](2026-12-23-hyperliquid-momentum-lento/analysis.json).

## Resultados

| Estratégia | Custo | CAGR | Total | Sharpe | Maior queda | 2023* | 2024 | 2025 | 2026 | Anos + | Maior moeda | Giro |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **S1** | base | **+5,4%** | +22,6% | **0,32** | −49,6% | +43,6% | +12,0% | −8,0% | −17,1% | 2 | FARTCOIN 79% | 146× |
| S1 | pess | −7,7% | −26,7% | −0,08 | −57,2% | +28,1% | −2,0% | −20,2% | −26,8% | 1 | — | 146× |
| S1 | maker | +11,3% | +51,7% | 0,49 | −48,0% | +50,6% | +18,4% | −2,5% | −12,7% | 2 | FARTCOIN 53% | 146× |
| **S2** | base | **+6,2%** | +26,4% | **0,35** | −37,3% | −2,3% | +14,8% | +18,2% | −4,6% | 2 | AVAX 42% | 147× |
| S2 | pess | −7,1% | −24,8% | −0,07 | −41,6% | −12,9% | +0,6% | +1,9% | −15,7% | 2 | — | 147× |
| S2 | maker | +12,2% | +56,7% | 0,52 | −36,3% | +2,5% | +21,2% | +25,6% | +0,4% | 4 | AVAX 28% | 147× |
| BTC comprar e segurar | base | −18,3% | −54,4% | 0,10 | −90,9% | +71,3% | +87,7% | −23,1% | −81,6% | 2 | — | 1× |
| Cesta igual PIT (Top 10) | base | −21,8% | −61,6% | 0,07 | −78,4% | +13,6% | +7,5% | −48,0% | −39,4% | 2 | — | 57× |

\* 2023 a partir de 31/01. "Maior moeda" é a fatia da moeda que mais contribuiu no ganho total líquido; sem ganho positivo, não se aplica.

**Pontas (pp somados em 4 anos, com *funding* e antes dos custos, iguais nos três custos):**
- S1: comprada **+63,7**, vendida **+6,5**.
- S2: comprada **+56,6**, vendida **+15,5**.

## Aplicação do critério
- **S1, rota base** (CAGR ≥ 15%, Sharpe ≥ 0,8, ≥ 3 de 4 anos positivos, nenhuma moeda > 50%): falha em todos os itens. CAGR 5,4%, Sharpe 0,32, 2 anos positivos e FARTCOIN com 79% do ganho.
- **S1, rota maker** (CAGR ≥ 20%, Sharpe ≥ 1,0, mesmas condições): falha. CAGR 11,3%, Sharpe 0,49, 2 anos positivos e FARTCOIN com 53%.
- **S2, candidata a shadow** (custo base, CAGR ≥ 20%, Sharpe ≥ 1,0, ≥ 3 de 4 anos, nenhuma moeda > 50%): falha. CAGR 6,2%, Sharpe 0,35 e 2 anos positivos.
- S1 não passa e S2 não é candidata, então o resultado é **PARAR**.

## O que o teste mostra
- **O giro caiu, mas o sinal caiu junto.** O giro foi de 340× (M2) para cerca de 146×, e o custo base de ~66 pp para ~29 pp em 4 anos. O sinal bruto também encolheu: na S1, a soma das pontas foi de ~94 pp para ~70 pp.
- **Instabilidade no tempo.** A S1 ganhou forte em 2023 (+43,6%) e perdeu em 2025 e 2026. A primeira metade rendeu +28,8% a.a. e a segunda −13,8% a.a. Isso parece um efeito de regime, não um sinal persistente.
- **Concentração.** Na S1, FARTCOIN responde por 79% do ganho líquido no custo base.
- **A vendida em moedas médias ajudou pouco.** Na S2, a ponta vendida rendeu +15,5 pp em 4 anos, mais que na S1, mas longe de compensar. O melhor resultado da S2 (maker: positivo nos 4 anos, +56,7% no total) tem Sharpe 0,52 e não decide o veredito.
- **Contra as referências**, as duas estratégias perderam menos que BTC e a cesta igual, que caíram mais de 50% no período. Isso é efeito da neutralidade parcial em dólar, não um retorno que passe nos critérios.

## Limites
- **S2 não é fora da amostra.** Foi desenhada depois do diagnóstico do Top 20.
- ***Funding* faltante, contado como 0, como pré-registrado:** 27 posição-dias na S1 e 857 na S2. Na S2, são cerca de 7,5% das ~11.400 posição-dias (8 moedas × 1.420 dias): moedas mantidas até 14 dias depois de sair do universo, além da janela de *funding* coletada.
  - A média diária do *funding* coletado é +0,027%, que favorece quem está vendido. Se todos esses dias fossem vendidos com peso 1/10 a essa média, a S2 ganharia cerca de **+2,3 pp em 4 anos**.
  - Mesmo usando o percentil 90 do valor absoluto (+0,166%/dia) todo dia, seriam ~14 pp, perto de +3,5 pp a.a., levando o CAGR base de ~6% para ~10%. Ainda muito abaixo do piso de 20%.
  - O veredito não depende disso. Nada foi baixado para completar.
- Volume da vela só da Hyperliquid. Fechamento diário, sem *stops* nem caminho intradiário. Execução maker não demonstrada.

## Encerramento
Com este resultado, a frente de momentum fica encerrada nos termos de D-018. Momentum testado até aqui:
1. Teste de 192 dias: PASSAR, explicado por viés de seleção.
2. Fora da amostra 2023–2026: PARAR.
3. Momentum lento S1/S2: PARAR.

Não há shadow candidato. Seguem só v5b e v6 na OCI, intocadas, até as leituras programadas (D-012 / D-013).

## Correção posterior (2026-12-23)
Ao preparar o teste do fator tamanho, verificou-se que **a API só tem *funding* a partir de 2023-05-12**. De 2023-01-30 (início desta avaliação) a 2023-05-11, cerca de 101 dias, o *funding* das posições contou como **zero**, embora a coleta tivesse marcado esses dias como cobertos. Por isso a contagem de "dias sem *funding*" saiu zero aqui. Além disso, faltou a taxa da última hora no último dia de cada intervalo baixado (corrigido no coletor).
- **Efeito estimado:** com o *funding* médio coletado (+0,027%/dia), 101 dias valem cerca de 2,7 pp sobre exposição bruta 1,0. No extremo de usar o percentil 90 do valor absoluto (0,166%/dia) todo dia a favor, seriam ~17 pp.
- **O veredito não muda.** Mesmo nesse extremo, nenhum CAGR no custo base alcançaria o piso: o maior chegaria perto de 10% a.a., contra pisos de 8% (fora da amostra, só para PARAR; M2 iria a ~5%) e de 15–20% (momentum lento).
