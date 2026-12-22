# Bloco 2, etapa A — reversão depois de choques de preço (Hyperliquid)

**Veredito pré-registrado: PARAR.** Nem o gatilho só de preço (B0) nem o mesmo gatilho filtrado por *funding* extremo (B1) teve média líquida positiva no horizonte principal de 24 h. Pelo [plano](../../plans/2026-12-22-hyperliquid-bloco2-pos-cascata.md), a etapa B (mapa de carteiras ao vivo) não é aberta.

Execução em 2026-12-22, autorizada pelo fundador, desta máquina local com IPv4 distinto da OCI; v5b e v6 intocadas. Script `tools/hyperliquid/bloco2_events.py` (5 testes). Dados em [2026-12-22-hyperliquid-bloco2-stage-a/](2026-12-22-hyperliquid-bloco2-stage-a/).

## Coleta
- **Consultas:** 1 `metaAndAssetCtxs` + 10 `candleSnapshot` 1 h + 111 `fundingHistory`, totalizando **121 consultas**, todas HTTP 200, sem 429, peso estimado ~5.900, R$ 0.
  - Piloto: BTC, 13 consultas.
  - Restante: 9 moedas, 108 consultas.
- **Moedas:** os 10 perps de maior volume em 2026-12-22 17:16 UTC, congelados antes da coleta: BTC, ETH, HYPE, ZEC, SOL, ONDO, NEAR, INIT, XRP, WLD.
- **Velas e *funding*:** 5.000 velas e 5.000 registros de *funding* por moeda, sem buracos.
- **Janela analisável:** 2026-06-27 a 2026-12-22, depois dos 30 dias usados para calcular σ.

## Regras (fixadas no plano antes dos dados)
- **Choque:** retorno de 1 h com |r| ≥ 3σ, sendo σ o desvio dos 720 retornos horários anteriores. Choques a menos de 6 h de outro choque na mesma moeda são ignorados.
- **Operação:** contra o choque, entrando na abertura da vela seguinte, com *funding* horário incluído.
- **Custos:** ida e volta de 39 bps no cenário base e 109 bps no pessimista.
- **Estatística:** IC 95% por *bootstrap* em blocos por dia.
- **Grupos:** B0 = todos os choques. B1 = choques com média de *funding* das 8 h anteriores no decil extremo dos 30 dias, do lado que perdeu.

## Resultado (bps por evento)

| Grupo | Horizonte | Eventos | Bruto | Líquido base | IC 95% base | Líquido pess. | Metades (base) |
|---|---|---|---|---|---|---|---|
| B0 | 1 h | 532 | −7,7 | −46,6 | [−73, −20] | −116,6 | −50,7 / −43,6 |
| B0 | 4 h | 532 | +23,7 | −14,9 | [−60, +31] | −84,9 | −45,0 / +7,4 |
| **B0** | **24 h** | 529 | −9,5 | **−48,7** | [−150, +55] | −118,7 | −113,0 / −0,8 |
| B1 | 1 h | 137 | +7,5 | −32,4 | [−84, +19] | −102,4 | −36,7 / −30,2 |
| B1 | 4 h | 137 | +18,8 | −24,1 | [−99, +46] | −94,1 | −23,4 / −24,4 |
| **B1** | **24 h** | 137 | −28,3 | **−91,9** | [−371, +120] | −161,9 | +25,5 / −153,2 |

- O resultado bruto fica perto de zero em todos os horizontes. Os custos (39 bps) e, em B1, o *funding* (−25 bps em 24 h) deixam tudo negativo.
- Filtrar por *funding* extremo (B1) não melhorou o resultado de B0. Em 24 h, piorou.

## Diagnósticos extras (pedido do fundador; só descritivos, não mudam o veredito)

**Queda × alta, líquido no custo base:**

| Grupo | Lado | Eventos | 1 h | 4 h | 24 h | IC 95% em 24 h |
|---|---|---|---|---|---|---|
| B0 | queda (compra após liquidação de comprados) | 243 | −10,9 | +14,5 | **+83,3** | [−33, +216] |
| B0 | alta (venda após *short squeeze*) | 289 | −76,7 | −39,6 | **−159,2** | [−319, −6] |
| B1 | queda | 74 | +2,9 | +17,4 | +80,8 | [−74, +247] |
| B1 | alta | 63 | −73,9 | −72,8 | −294,7 | [−791, +126] |

- **Vender depois de alta brusca perde com clareza:** −159 bps em 24 h, com IC inteiro abaixo de zero. A alta tende a continuar.
- **Comprar depois de queda brusca fica positivo em 24 h (+83 bps)**, mas o IC inclui zero e o resultado não sobrevive aos critérios do plano:
  - um único dia explica 53% do ganho, acima do limite de 40%;
  - no cenário pessimista sobram só +13 bps.
- Este é um recorte escolhido depois de ver os dados, num período de BTC em queda. Não é sinal aprovado; seria uma hipótese nova, que exigiria outro teste.
- **Repique de 1 h:** não paga custos em nenhum lado.
- **Por moeda (B0, 24 h):** só SOL (+18) e NEAR (+46) ficaram positivas; INIT (−149) e XRP (−98) foram as piores.

## A0 — cache local, 0 consultas (indício fraco)
- **Método:** a cada mês, as contas voláteis são definidas só com dados até o mês anterior (≥ 12 meses, reprovadas na consistência, terço de maior desvio). Comparou-se o resultado mediano delas com o BTC do mês seguinte.
- **Resultado:** 18 meses (2025-06 a 2026-11), grupos de 21 a 417 contas. Correlação com o BTC do mês seguinte de **+0,17**; o lado contrário acertou a direção em 10 de 18 meses (56%). A correlação com o BTC do mesmo mês é de +0,56, ou seja, o grupo acompanha o mercado.
- **Leitura:** nenhum sinal contrário; compatível com ruído. Dados em [a0.json](2026-12-22-hyperliquid-bloco2-stage-a/a0.json).

## Limites
- **Janela:** são só ~6 meses, majoritariamente de BTC em queda.
- **Velas de 1 h:** escondem o caminho dentro da hora.
- **Moedas:** os 10 perps de hoje (viés de sobrevivência do volume).
- **Manada:** o *funding* é um indicador grosseiro dela. Com ele não deu nada, mas isso não testa o mapa de carteiras em si. Pela regra do plano, porém, sem reversão pública que pague custos o mapa teria que criar a vantagem sozinho, e o Bloco 2 para aqui.
