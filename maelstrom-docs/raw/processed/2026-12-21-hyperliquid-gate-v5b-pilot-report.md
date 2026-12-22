# Gate v5b — relatório do piloto (fase 1)

**Data:** 2026-12-21. **Protocolo:** [Gate v5b — persistência da seleção](../../plans/2026-12-21-hyperliquid-gate-v5b.md), aprovado pelo fundador nesta data junto com a criação do script e a execução **somente do piloto**. A fase 2 não está autorizada.

## Execução
- Script: `tools/hyperliquid/gate_v5b.py` (12 testes em `test_gate_v5b.py`; suíte de `tools/hyperliquid` com 86 testes passando).
- Origem: máquina local; IPv4 de saída reconferido como diferente do da OCI imediatamente antes; sem rota IPv6. Nenhum serviço, watchlist ou dado da OCI foi tocado.
- Amostra: 100 contas sorteadas das 1.970 de `portfolio_screened` da v5b (semente `20261221`).
- Chamadas: **100** `portfolio`, todas **HTTP 200**, nenhum 429, nenhuma parada; de 15:55:39 a 15:59:51 UTC.
- Peso: 2.100 estimado (21 por chamada), teto reservado de 3.000; pico de **483** em qualquer janela de 60 s, abaixo do teto de 600.
- Dados: só `perpAllTime` de cada conta, em [portfolio-perp.json.gz](2026-12-21-hyperliquid-gate-v5b/portfolio-perp.json.gz); registro das chamadas em [requests.json](2026-12-21-hyperliquid-gate-v5b/requests.json); contagens em [analysis-pilot.json](2026-12-21-hyperliquid-gate-v5b/analysis-pilot.json).

## Cobertura (o piloto não olha desempenho futuro)
| Corte | Sem perps | Inelegíveis (< 12 meses) | Aprovados (A) | Reprovados (B) | A projetado em 1.970 (IC95) |
|---|---|---|---|---|---|
| 2026-02 | 0 | 77 | 1 | 22 | 20 (0–107) |
| 2026-05 | 0 | 72 | 2 | 26 | 39 (5–139) |
| 2026-08 | 0 | 66 | 6 | 28 | 118 (44–248) |

## Decisão pela regra pré-registrada
Nem todos os cortes projetam menos de 30 aprovados, então a regra manda **seguir para a fase 2**, que exige nova autorização.

**Risco registrado:** o veredito exige pelo menos 2 cortes com ≥ 30 aprovados e ≥ 30 reprovados com dados futuros. O corte de 2026-08 deve passar; o de 2026-05 se apoia em 2 contas do piloto e pode ficar abaixo de 30; o de 2026-02 provavelmente fica. Há chance relevante de a varredura completa terminar **INCONCLUSIVO** por falta de cortes válidos, mesmo sem nenhum problema nos dados. Qualquer emenda ao protocolo por causa disso precisa ser decidida e registrada antes da fase 2; o piloto só mediu contagens, não desempenho.

## Fase 2 (não executada)
1.870 contas restantes; ≈ 39.300 de peso estimado (teto reservado de 56.100), ≈ 80–95 min no mesmo ritmo.
