# Fator tamanho/diluição ("vender o lixo" sistemático), 2023–2026 (Hyperliquid)

**Status:** **executado em 2026-12-23: PARAR** por margem estreita (G1 e G2 com +10,4% a.a. e Sharpe 0,55 no custo base). Veredito aceito pelo fundador, frente encerrada ([D-020](../DECISIONS.md)). Os 216 arquivos brutos de *funding* seguem fora do git, conferidos pelo `manifest.json` (SHA-256). Veja o [relatório](../raw/processed/2026-12-23-hyperliquid-fator-tamanho-report.md), que também corrige a emenda abaixo: 51 moedas não têm *funding* na API em parte de 2023. Plano pré-registrado em 2026-12-23 **antes** de baixar o *funding* faltante e antes de qualquer simulação. Frente nova e separada, aberta pelo fundador ([D-019](../DECISIONS.md)). Não altera D-012 (copy trading) nem D-018 (momentum encerrado). v5b e v6 não são tocadas. Coleta desta máquina local, com IPv4 distinto da OCI, só POST `/info` gratuito, teto de 600 de peso por minuto, parada no primeiro erro ou HTTP 429. Papel, R$ 0, sem capital nem ordens (D-009).

## Pergunta
Comprar BTC e ETH e vender uma cesta larga de altcoins médias, escolhidas só pelo volume na data, rende de forma estável de 2023 a 2026 depois de custos e *funding*? A ideia vem dos maiores vaults independentes ([Vaults de Referência](../wiki/vaults-referencia-hyperliquid.md)), mas sem escolher HYPE depois e sem ranking de momentum.

## Dados
- **Velas diárias:** as 235 já em disco do [teste de momentum fora da amostra](2026-12-22-hyperliquid-momentum-oos.md), conferidas pelo `manifest.json`. Incluem as 58 delistadas.
- ***Funding*:** reaproveita os 120 arquivos já em disco sem alterá-los. Baixa só os dias que faltam, para uma pasta nova (`2026-12-23-hyperliquid-fator-tamanho/funding/`, fora do git, com manifesto próprio). Linhas com o mesmo horário contam uma vez.
- **Dias de *funding* necessários:**
  - BTC e ETH em todos os dias da avaliação;
  - cada moeda vendida, nos dias em que fica na carteira;
  - os 7 dias até cada troca, para todas as moedas da faixa 31–70 (filtro da G2).
- **Orçamento:** estimado antes de baixar. Com menos de ~1.000 consultas e ~90 minutos, faz piloto de 2 moedas e segue direto. Acima disso, pede aprovação ao fundador.

## Emenda antes da coleta (2026-12-23)
Ao montar a estimativa, sem nenhuma simulação, os dados em disco mostraram três fatos. Nenhum muda as regras de G1 e G2.
- **A API só tem *funding* a partir de 2023-05-12**, para todas as moedas. O início em 2023-06-01 fica dentro do histórico. *(Corrigido depois da coleta: vale para as moedas grandes; 51 moedas da faixa só têm taxas a partir de datas posteriores, ver o relatório.)*
- **Até 2023-06-07 a API guarda uma taxa de 8 h a cada 8 h**, com magnitude cerca de 7× a horária. Somá-las por dia é correto. Taxas horárias desde 2023-06-08.
- **Corrigido no coletor (`fetch_days` em `tools/hyperliquid/momentum_oos.py`):** a taxa da última hora de cada dia vence alguns milissegundos depois das 00:00 seguintes, e o pedido terminava às 00:00 exatas. O último dia de cada intervalo do cache antigo ficou sem essa hora. Agora:
  - o pedido vai até 00:00 + 1 h − 1 ms;
  - no cache do momentum, o último dia de cada intervalo não conta como coberto e é baixado de novo para a pasta deste teste.
- **Contagem de lacunas:** são contados os dias de posição sem nenhuma taxa e os com menos taxas que o esperado (24 por dia desde 2023-06-08; 3 antes).
- **Orçamento medido:** 214 moedas passam pela faixa 31–70 (50 delistadas). Faltam 55.221 dias-moeda de *funding* em 216 moedas, cerca de **2.917 consultas e 124.600 de peso**, perto de **4 horas** a ≤ 600 de peso por minuto. Acima do limite de ~1.000 consultas e ~90 minutos, então a coleta **aguarda aprovação do fundador**.
- **Aprovação (2026-12-23):** o fundador aprovou a coleta com teto de **960 de peso por minuto**, porque o IP local não tem outro serviço competindo. Primeiro um piloto de 2 moedas (0G ativa e AI delistada: 17 consultas, todas 200); parada imediata no primeiro erro ou 429; depois de um 429, retomar do cache com teto de 750.

## Universo point-in-time
- Ranking diário por volume em dólar dos 30 dias anteriores (Σ fechamento × volume), só moedas com fechamento nos 30 dias. É o mesmo ranking de `universe.json`.
- **Faixa vendida:** posições **31 a 70** do ranking do dia da troca, sem BTC e ETH.
- **Início:** primeiro dia com pelo menos 70 moedas elegíveis, **2023-06-01** (medido nas velas, antes de qualquer retorno). Em 2023-01-30 havia só 54 elegíveis. O ano de 2023 fica parcial.

## Regras (fixas, sem calibrar)
- **G1 (pura):**
  - comprado 25% em BTC e 25% em ETH;
  - vendido 50% numa cesta de pesos iguais das moedas da faixa 31–70 (1,25% cada com 40 moedas);
  - exposição bruta de 1,0×.
- **G2 (filtro de *funding*):** igual à G1, mas na troca exclui da ponta vendida toda moeda com *funding* médio diário dos 7 dias até a troca × 365 **< −20% a.a.**, ou seja, quando o vendido pagaria caro. Os 50% se dividem igualmente entre as moedas restantes. Moeda sem nenhum *funding* nesses 7 dias não é excluída.
- **Trocas:** no primeiro dia e a cada **30 dias**, no fechamento diário. Entre trocas não há negociação: os pesos andam com os preços.
- **Delistagem:** se uma moeda da carteira deixa de ter fechamento, a posição é liquidada no último fechamento disponível, sem custo de negociação, e o peso fica em caixa até a próxima troca. Esses eventos são contados e o resultado de cada um é reportado.
- **Diagnóstico de volatilidade (não decide):** G1 e G2 com alvo de 2,1%/dia. Na troca, a exposição é min(1, 0,021 / desvio diário dos 14 dias anteriores da carteira nova).
- ***Funding*:** taxas horárias reais, somadas por dia UTC (a hora que termina em t pertence ao dia de t − 1 ms). O vendido recebe *funding* positivo e paga o negativo. A análise só roda se todo dia necessário estiver coberto pela coleta. Também são contados os dias de posição com menos de 24 taxas horárias.

## Custos (por lado)

| Cenário | Altcoins | BTC e ETH |
|---|---|---|
| Base | 25 bps (50 ida e volta) | 19,5 bps (39 ida e volta) |
| Pessimista | 60 bps (120 ida e volta) | 54,5 bps (109 ida e volta) |
| Maker (diagnóstico) | 7,5 bps (15 ida e volta) | 7,5 bps (15 ida e volta) |

O fundador fixou o pessimista em 120 bps para a ponta altcoin. Para BTC e ETH, usa-se o pessimista já usado antes (109 bps), e o maker de 15 bps vale para tudo.

## Medidas
Para G1 e G2, nos três custos:
- CAGR, retorno total, Sharpe (√365) e maior queda;
- retorno por ano (2023 parcial, 2024, 2025 e 2026 até 21/12) e CAGR das duas metades;
- pontas comprada e vendida, com *funding* e antes dos custos;
- *funding* total da ponta vendida;
- giro;
- moeda com maior fatia do ganho;
- delistagens.

Referências: comprar e segurar BTC e a cesta 25/25 BTC/ETH sem a ponta vendida.

## Critério pré-registrado (custo base, período completo)
- **PASSAR** (justifica estudar um shadow ao vivo, com autorização própria): G1 ou G2 com, ao mesmo tempo:
  - CAGR ≥ **15% a.a.**;
  - Sharpe ≥ **0,8**;
  - maior queda ≤ **35%**;
  - estabilidade: positivo em **pelo menos 3 dos 4 anos**, **ou** CAGR positivo nas duas metades com nenhuma moeda acima de **30%** do ganho.
- **PARAR:** G1 e G2 falham as duas, cada uma com CAGR < **10% a.a.** ou Sharpe < **0,6**.
- **INCONCLUSIVO:** os demais casos.

Leitura do critério do fundador: "2023–2026 equilibrado sem 1 única moeda > 30% do ganho" foi interpretado como a rota alternativa de estabilidade (duas metades positivas e nenhuma moeda acima de 30%). Custo pessimista, maker, diagnóstico de volatilidade e referências são reportados, mas não decidem.

## Limites esperados
- 2023 parcial (a partir de junho). A faixa 31–70 de 2023 é bem menos líquida que a de 2026.
- Volume da vela só da Hyperliquid. Fechamento diário, sem *stops* nem caminho intradiário. Sem modelo de *short squeeze* além do preço diário.
- Liquidação de delistadas no último fechamento é uma aproximação do preço real de liquidação.

## Próximos passos
1. Commitar este plano, depois o script e os testes.
2. Estimar o *funding* faltante e seguir conforme o orçamento.
3. Rodar a análise, escrever o relatório, atualizar wiki e log, rodar testes e `wiki-lint --strict` e commitar no main.
