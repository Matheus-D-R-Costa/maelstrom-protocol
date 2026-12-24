# Porta de entrada do V4: existe calendário de *unlocks* da época, e há eventos suficientes?

**Status:** **executada em 2026-12-24: ENCERRAR V4**, ver [relatório](../raw/processed/2026-12-24-unlocks-porta-report.md). Regra registrada em 2026-12-24, **antes de contar qualquer evento**. Só responde se um teste de *short* por *token unlocks* seria possível. Autorizada pelo fundador ([D-029](../DECISIONS.md)). Só leitura, R$ 0, **sem olhar preços nem retornos**; v5b e v6 intocadas.

**Já visto ao escrever:** o formato das capturas (campos, número de projetos e de eventos brutos por captura). Nenhuma contagem de *cliffs* por tamanho ou por moeda da Hyperliquid.

## Fonte
Capturas da página pública `defillama.com/unlocks` na Wayback Machine (Internet Archive). Cada captura traz, no JSON da página, os cronogramas passados e futuros e a oferta circulante daquela data; o carimbo de tempo é de terceiro.
- Até duas capturas por mês, de set/2023 a dez/2026. Captura cortada ou sem JSON legível não conta.
- A API de *unlocks* da DefiLlama é paga e não foi usada.
- As capturas têm campos de preço. O script lê só nome, símbolo, oferta circulante e eventos.
- Das velas em disco, lê só as datas, para saber se o perp existia.

## Regra
- **Conhecido antes:** cada evento usa a última captura legível feita ≥ 14 dias antes dele.
- ***Cliff*:** evento descrito como "A cliff of…", de 2024-01-01 a 2026-11-30, fora a categoria `noncirculating`, quando informada.
- **Tamanho:** *cliffs* da mesma moeda a até 3 dias um do outro contam como um. Soma ÷ oferta circulante na captura ≥ 2%.
- **Moeda:** símbolo igual ao do perp da Hyperliquid (sem o `k` de kPEPE e afins), com vela em algum dos 3 dias até o evento e também 14 a 21 dias antes. Símbolo com mais de um projeto na mesma captura é excluído.

## Critério
1. **Fonte da época:** para todo mês do período, há captura legível feita nos 120 dias anteriores ao seu início.
2. **Quantidade:** ≥ 200 *cliffs* pela regra acima.

As duas valem: dá direito a **propor** um plano, com nova decisão do fundador (retoma a família de D-020). Uma falha: V4 encerrado.

**Diagnósticos, que não decidem:** antecedência de 7 e 28 dias; eventos independentes (no máximo um por moeda a cada 28 dias); só investidores e equipe; moedas distintas; idade da captura; e quantos *cliffs* previstos aparecem iguais (±3 dias, ±20%) na primeira captura feita depois do evento.

## Execução
```bash
python3 -m tools.hyperliquid.unlock_gate
```
