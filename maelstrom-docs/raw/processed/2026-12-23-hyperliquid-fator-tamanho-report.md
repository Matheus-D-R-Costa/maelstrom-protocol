# Fator tamanho/diluição G1/G2, 2023–2026 — relatório (Hyperliquid)

**Veredito pré-registrado: PARAR, por margem estreita. Aceito pelo fundador; frente encerrada ([D-020](../../DECISIONS.md)).** No custo base, G1 e G2 renderam **+10,4% a.a.** com **Sharpe 0,55**. Passam no piso de CAGR de 10% para PARAR, mas ficam abaixo do Sharpe de 0,6. Também ficam longe de PASSAR, que exige CAGR ≥ 15% e Sharpe ≥ 0,8, e só 2 de 4 anos foram positivos. O veredito é sensível a uma lacuna da API em 2023 (ver Limites). Em nenhum cenário testado a estratégia passaria; no máximo cairia em INCONCLUSIVO. O plano foi pré-registrado antes da coleta e da simulação: [fator tamanho](../../plans/2026-12-23-hyperliquid-fator-tamanho.md) ([D-019](../../DECISIONS.md)). Papel, R$ 0, sem capital nem ordens; v5b e v6 não foram tocadas.

## Execução
- **Coleta desta máquina local**, com IPv4 distinto da OCI, só POST `/info` gratuito, teto de 960 de peso por minuto (aprovado pelo fundador):
  - piloto de 17 consultas;
  - coleta de 2.662 consultas, de 09:24 a 11:37 de Brasília.
  - Total **2.679 consultas, todas HTTP 200**, nenhum 429, peso 113.752, registradas em [`requests.json`](2026-12-23-hyperliquid-fator-tamanho/requests.json).
  - Depois, 3 consultas manuais de diagnóstico (`fundingHistory` de CELO), também 200, fora do registro.
- **Dados brutos fora do git.** O [`manifest.json`](2026-12-23-hyperliquid-fator-tamanho/manifest.json) lista 216 arquivos de *funding* novos (35,3 MB) com SHA-256; o agregado é `7136e718…`. As 235 velas e os 120 arquivos de *funding* do [momentum fora da amostra](2026-12-22-hyperliquid-momentum-oos-report.md) foram reaproveitados sem alteração.
- **Cobertura completa.** Antes da análise, nenhum dia necessário ficou sem coleta (`missing` vazio), e a análise se recusaria a rodar se ficasse.
- **Período e universo:**
  - script `tools/hyperliquid/size_factor.py`, commitado com testes antes da coleta;
  - avaliação de 2023-06-01 a 2026-12-21: **1.299 dias, 44 trocas**;
  - 214 moedas passaram pela faixa 31–70, das quais 50 estão hoje delistadas;
  - resultado bruto em [`analysis.json`](2026-12-23-hyperliquid-fator-tamanho/analysis.json).

## Resultados

| Carteira | Custo | CAGR | Total | Sharpe | Maior queda | 2023* | 2024 | 2025 | 2026 | Anos + | Metades (a.a.) | Maior moeda | Giro |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **G1** | base | **+10,4%** | +42,3% | **0,55** | −23,5% | −16,8% | +28,8% | +39,7% | −5,0% | 2 | +14,4% / +6,5% | BTC 25% | 21,5× |
| G1 | pess | +8,0% | +31,5% | 0,45 | −24,4% | −18,0% | +26,4% | +36,7% | −7,2% | 2 | +12,1% / +4,0% | BTC 28% | 21,5× |
| G1 | maker | +11,6% | +47,7% | 0,60 | −23,2% | −16,2% | +30,0% | +41,2% | −4,0% | 2 | +15,6% / +7,7% | BTC 23% | 21,5× |
| **G2** | base | **+10,4%** | +42,4% | **0,55** | −24,5% | −17,8% | +26,7% | +39,3% | −1,8% | 2 | +12,5% / +8,4% | BTC 24% | 23,0× |
| G2 | pess | +7,9% | +30,9% | 0,44 | −25,4% | −19,1% | +24,2% | +35,9% | −4,2% | 2 | +10,1% / +5,7% | BTC 28% | 23,0× |
| G2 | maker | +11,7% | +48,2% | 0,60 | −24,0% | −17,2% | +27,9% | +40,9% | −0,7% | 2 | +13,7% / +9,7% | BTC 23% | 23,0× |
| G1 alvo de vol. | base | +10,5% | +42,7% | 0,56 | −23,5% | −16,8% | +28,8% | +40,2% | −5,0% | 2 | +14,4% / +6,7% | BTC 26% | 21,4× |
| G2 alvo de vol. | base | +10,4% | +42,2% | 0,55 | −24,5% | −17,8% | +26,7% | +39,1% | −1,8% | 2 | +12,5% / +8,3% | BTC 27% | 23,0× |
| BTC comprar e segurar | base | +0,4% | +1,6% | 0,25 | −68,2% | +43,7% | +73,8% | −16,0% | −51,6% | 2 | +54,2% / −34,5% | — | 1,5× |
| 25% BTC + 25% ETH, sem vendidos | base | −0,1% | −0,4% | 0,13 | −42,3% | +12,4% | +23,8% | −2,8% | −26,4% | 2 | +9,8% / −9,2% | — | 2,1× |

\* 2023 a partir de 01/06. "Maior moeda" é a fatia da moeda que mais contribuiu no ganho total líquido. O alvo de volatilidade quase nunca reduziu a exposição.

**Pontas (pp somados no período, com *funding* e antes dos custos, iguais nos três custos):**
- G1: comprada **+13,4**, vendida **+36,2**. O *funding* recebido pela vendida foi **+12,1 pp**.
- G2: comprada **+13,7**, vendida **+36,8**. O *funding* recebido pela vendida foi **+23,2 pp**: o filtro tira as moedas que cobrariam caro do vendido.
- Maiores perdas por moeda: HPOS (−5,6 pp) e PENGU (−4,6 a −5,9 pp), alta forte enquanto estavam vendidas.

**Delistagens:** 6 moedas saíram da carteira vendida (MATIC, JELLY, MKR, NEIROETH, LAUNCHCOIN, VINE). Na G1, as 6 somaram cerca de +0,6 pp.

## Aplicação do critério (custo base, período completo)
- **PASSAR:** falha nas duas carteiras.
  - CAGR 10,4% contra 15% e Sharpe 0,55 contra 0,8.
  - Só 2 de 4 anos positivos.
  - A rota alternativa também falha: as duas metades são positivas, mas o CAGR e o Sharpe continuam abaixo dos pisos.
  - A maior queda (23,5% a 24,5%) e a concentração (BTC ≤ 25%) passariam.
- **PARAR:** G1 e G2 têm Sharpe < 0,6. O CAGR fica acima de 10%, mas basta um dos dois. Resultado: **PARAR**.
- O custo maker chega a Sharpe 0,60 com CAGR 11,6–11,7%. Pelo plano, é diagnóstico e não decide.

## O que o teste mostra
- **A ponta vendida funciona; a comprada pouco ajuda.** A cesta 31–70 vendida rendeu +36 pp, um terço em *funding*. Os 25/25 em BTC/ETH sozinhos terminaram no zero (−0,1% a.a.).
- **Proteção relativa real.** No período, BTC caiu 68% do pico e a cesta 25/25 caiu 42%; G1 e G2 caíram ~24%. Em 2026, ano em que BTC perdeu 52%, G1 perdeu 5% e G2 2%.
- **Mas o retorno é irregular e decai.**
  - 2023 (jun–dez) perdeu ~17%: as altcoins médias subiram forte no fim de 2023, e o vendido pagou.
  - 2024 e 2025 renderam +27% a +40%.
  - A segunda metade rende cerca da metade da primeira.
- **G2 ≈ G1.** O filtro de *funding* dobra o *funding* recebido, mas a parte de preço da vendida cai na mesma medida: de ~24 pp na G1 para ~14 pp na G2. As moedas com *funding* muito negativo tendiam a cair depois. No total empata e só suaviza 2026.
- **Custo pesa pouco.** Com giro de ~22× em 3,6 anos, o pessimista tira ~2,5 pp a.a. e o maker acrescenta ~1,2 pp. O sinal não é consumido pelo giro, ao contrário do momentum.

## Limites
- **Lacuna de *funding* na API em 2023.** A emenda do plano dizia que a API tem *funding* desde 2023-05-12 para todas as moedas. Isso vale para as moedas grandes, mas não para todas.
  - 51 moedas da faixa vendida têm velas em 2023 sem nenhuma taxa de *funding* na API até datas posteriores. Por exemplo, a primeira taxa de CELO é de 2024-09-25, conferida com 3 consultas diretas.
  - A coleta pediu esses dias e recebeu respostas vazias, então eles contam como cobertos com *funding* zero.
  - São **4.982 posição-dias**, todos entre 2023-06-02 e 2023-11-28: **58% das posições vendidas de 2023**. De 2024 a 2026, zero.
  - Também houve 70 a 72 posição-dias com menos taxas horárias que o esperado.
- **Sensibilidade a essa lacuna** (diagnóstico ad hoc, não pré-registrado; não muda o veredito):

  | Lacuna preenchida com | G1 | G2 |
  |---|---|---|
  | zero (pré-registrado) | +10,4% a.a., Sharpe 0,55 | +10,4% a.a., Sharpe 0,55 |
  | média do dia nas moedas com dado | +9,1% a.a., Sharpe 0,50 | +13,5% a.a., Sharpe 0,66 |
  | percentil 75 do dia | +10,4% a.a., Sharpe 0,55 | +12,0% a.a., Sharpe 0,61 |

  - Na G2, a melhora vem sobretudo do filtro: o valor imputado passa a excluir moedas sem dado. É artefato, não *funding* recebido.
  - **Em nenhum caso há PASSAR.** Com a lacuna preenchida, a G2 sairia de PARAR para INCONCLUSIVO.
- **Janela 2024–2026, escolhida depois de ver o resultado** (diagnóstico, não decide): G1 +19,7% a.a., Sharpe 0,90, queda −19,8%; G2 +20,3% a.a., Sharpe 0,90.
  - Ela exclui justamente o ano ruim, então é viés de seleção. Também não corrige a perda de 2023, que veio sobretudo de preço.
  - 2026 já é negativo nas duas carteiras.
- **Momentum não afetado.** No cache do momentum fora da amostra, só 48 dias-moeda ficaram vazios depois de 2023-05-12, todos até 2023-05-25. É desprezível, e as correções já publicadas seguem valendo.
- **Aproximações do modelo:**
  - volume da vela só da Hyperliquid;
  - fechamento diário, sem *stops* nem caminho intradiário;
  - sem modelo de *short squeeze* além do preço diário;
  - liquidação de delistada no último fechamento;
  - execução maker não demonstrada.

## Encerramento
Pelo critério pré-registrado, **PARAR**. O fundador aceitou o veredito sem usar o recorte 2024–2026 e encerrou a frente ([D-020](../../DECISIONS.md)). Nenhuma frente nova abre sem o aval dele. A ponta vendida em altcoins médias tem sinal (+36 pp, com proteção forte em quedas), mas, como carteira, não atingiu Sharpe 0,6 nem 3 anos positivos. Seguem só v5b e v6 na OCI, intocadas, até as leituras programadas (D-012 / D-013).
