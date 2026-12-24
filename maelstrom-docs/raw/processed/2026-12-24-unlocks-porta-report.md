# Relatório: porta de entrada do V4, *token unlocks* (D-029) — ENCERRAR V4

**Data:** 2026-12-24. **Regra:** [porta de entrada](../../plans/2026-12-24-unlocks-porta-entrada.md), commitada com script e testes antes de contar (`0077dfe`). **Script:** [`unlock_gate.py`](../../../tools/hyperliquid/unlock_gate.py). R$ 0, nenhum preço ou retorno analisado, v5b e v6 intocadas.

## Resultado

| Critério | Exigido | Obtido |
|---|---|---|
| Fonte gratuita da época | captura legível nos 120 dias antes de cada mês | **quase**: falta para ago e set/2024 |
| *Cliffs* ≥ 2% conhecidos 14 dias antes | ≥ 200 | **22**, em 20 moedas |

As duas condições falham, e pela regra uma bastava. **V4 encerrado.**

## 1. A fonte existe, com buracos
- As capturas de `defillama.com/unlocks` na Wayback Machine trazem os cronogramas e a oferta circulante de cada data, com carimbo de terceiro. Foram 30 capturas úteis, de out/2023 a out/2026.
- 117 dos 235 perps da Hyperliquid têm calendário nelas.
- **Qualidade:** dos 22 *cliffs* previstos, 19 aparecem iguais na primeira captura posterior (±3 dias, ±20%).
- **Buracos:**
  - 6 capturas vieram cortadas pelo arquivo e 1 (03/08/2024) não abre, só redireciona para a de setembro;
  - desde nov/2026 a página não traz mais o cronograma, então a fonte não serve para acompanhar daqui para a frente;
  - a API oficial de *unlocks* da DefiLlama é paga (HTTP 402) e não foi usada; o repositório original de cronogramas não está mais público, embora haja cópias de terceiros, não examinadas.

## 2. Faltam *cliffs*
- A contagem é 29 com 7 dias de antecedência e 16 com 28 dias. Só investidores e equipe: 19.
- São eventos grandes (mediana de 19% da oferta circulante), mas raros: em geral, um por moeda.

**Diagnóstico depois do resultado, não pré-registrado.** A regra conta só o que a fonte descreve como "A cliff of…". Muitas moedas liberam em lotes mensais, descritos de outra forma:

| Definição | Conhecidos 14 dias antes | Sem exigir que se soubesse antes |
|---|---|---|
| Só *cliffs* (regra) | **22** (20 moedas) | 94 (43 moedas) |
| *Cliffs* + lotes mensais ≥ 2% | 227 (43 moedas) | 452 (56 moedas) |

- **Para *cliffs* de verdade, a conclusão é firme:** nem um calendário perfeito chegaria a 200.
- **Com os lotes mensais, o número passaria de 200.** Isso não reabre o V4, por dois motivos:
  - a definição seria trocada depois de ver a contagem;
  - já não é o mesmo teste. Seis moedas (MAV, APT, SUI, GMT, CYBER, OP) somam 43% dos eventos. Com liberação todo mês, uma janela de 28 dias quase emenda na seguinte: fica-se vendido o tempo todo em moedas de alta emissão, sem período limpo para comparar. Isso é um fator de diluição, parente do fator tamanho encerrado em [D-020](../../DECISIONS.md), e não um evento.

## Correções feitas durante a execução
Nenhuma muda a regra nem o resultado de 22:
- um evento sem quantidade passou a contar como zero;
- capturas do layout novo, sem cronograma, eram tratadas como legíveis; passaram a ilegíveis, com teste.

## Limites
- Símbolos iguais podem ser projetos diferentes; os ambíguos na mesma captura saíram, e a lista das 20 moedas foi conferida pelo nome do projeto.
- A oferta circulante é a da DefiLlama, derivada do cronograma.
- Metade dos perps não tem calendário na fonte. O total real de *cliffs* é maior que o medido, mas não verificável aqui.

## Dados
Brutos (40 capturas) fora do git, com [`manifest.json`](2026-12-24-unlocks-porta/manifest.json) (SHA-256). Contagem em [`gate.json`](2026-12-24-unlocks-porta/gate.json).

## Consequência
Conforme [D-029](../../DECISIONS.md), o V4 está encerrado e a pesquisa fica pausada até as leituras de v5b e v6 em 19–21/01.
