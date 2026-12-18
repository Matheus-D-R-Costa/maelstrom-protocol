# Corrigenda da análise de acumulação — 2026-12-09

## Evidência e alcance

Revisão do assistente, com reprodução offline e testes. Os relatórios antigos e os eventos brutos foram preservados. O pré-registro e o manifesto da campanha não foram reescritos. Esta correção não altera decisões seladas nem autoriza capital.

Referências de código anteriores à correção:

- `harness.py`: SHA-256 `ced57932445528724ee499fd21d022c22aac8273bcb88620956cbe33288bbafc`.
- `accumulation_harness.py`: SHA-256 `bfe3a75487130d5a976478becad3de54ef527fdf5f6698bc86b5d9f54cbbc488` (também registrado no manifesto).

Não há cópia integral dos dois fontes antigos nesta corrigenda; os hashes identificam as versões e os trechos abaixo preservam as causas identificadas. Os JSONs antigos permanecem nos caminhos originais.

## Causas confirmadas

1. O ramo canônico de `orient_events` fazia somente `stats["unchanged"] += 1`, sem preencher `quote_mint` e `base_mint`. O filtro `e.get("quote_mint") == quote_mint` de `build` excluía as pools canônicas.
2. O ramo invertido trocava `event_type`, `pool_base_reserves` e `pool_quote_reserves`, mas preservava `base_amount`/`quote_amount` originais. O A0/FLOW somava tokens como se fossem lamports de SOL.
3. A simulação de taxas aplicava todos os descontos no input. Agora distingue o lado de cobrança conforme o tipo nativo, ainda como aproximação de produto constante; não é implementação exata de todas as variantes PumpSwap.

A normalização v2 preenche ambos os mints nas duas orientações, troca montantes/reservas de usuário quando disponíveis e preserva tipo/mints/montantes nativos. Os valores de taxas e limites de quote do evento continuam nas unidades nativas, identificadas por `fee_mint`.

Testes verificam equivalência de fluxo e retorno sem taxa para duas representações da mesma operação, presença dos mints, ausência de mutação do registro de entrada e exportação explícita de sinais sem entrada/saída.

## Recálculo da janela técnica

Mesmos dados e parâmetros de sinal; nova versão `orientation-units-v2`. Não houve nova coleta nem consulta RPC nesta correção.

| Horizonte | Braço | Sinais | Precificados | Mediana modelada | Média aparada |
|---|---|---:|---:|---:|---:|
| 5 min | B0 | 379 | 274 | −0,4523% | −1,0756% |
| 5 min | B1 | 197 | 179 | −0,3721% | −1,3090% |
| 5 min | A0 | 49 | 48 | +2,5918% | −3,8540% |
| 5 min | FLOW | 209 | 158 | +1,0010% | +0,1185% |
| 1 min | B0 | 1.657 | 1.362 | −0,4917% | −0,3601% |
| 1 min | B1 | 954 | 900 | −0,4861% | −0,4504% |
| 1 min | A0 | 154 | 151 | −0,0445% | −1,4764% |
| 1 min | FLOW | 830 | 709 | −0,3032% | −0,0379% |

**Os +4,35% anteriores foram retirados como evidência.** O recálculo também não demonstra lucro: uma janela, sinais censurados, média aparada A0 negativa e custo de rede/tips ainda ausente.

Resultados novos, com código e fontes identificados por hash:

- [5 min v2](2026-12-09-accumulation-technical/technical-15m-h300-v2.json).
- [1 min v2](2026-12-09-accumulation-technical/technical-15m-h60-v2.json).

Cada braço exporta `trades`: sinal, carteira, pool, slot, entrada, saída real e alvo, reservas, fluxo de disparo, taxas e status. Status ausentes, `last_known` e outliers não desaparecem do registro individual, embora os agregados históricos mantenham suas exclusões explícitas.

## Portfólio e cenários

Foi preparado `tools/p0_pumpswap/risk_scenarios.py`, com posição fixa, caixa, reserva, Kmax, exclusão de sobreposição por pool, pausa diária e hard kill. Reprecifica o impacto para o tamanho em BRL usando câmbio explicitamente fornecido.

O [replay ilustrativo](2026-12-09-accumulation-technical/risk-illustrative-v2.json) usa **R$900/SOL e R$1,80 de rede por ciclo apenas como hipóteses**. Não são cotações nem custos medidos. Estados sem preço confiável são tratados como perda integral nesse cenário conservador. Não foi calculada probabilidade de ruína com a janela técnica.

O bootstrap por blocos está implementado e testado com dados sintéticos. Exige ao menos três fontes distintas e não transforma 12 janelas esparsas em evidência de risco de longo prazo.

## Limitação concreta de D-005

Três posições de R$50 podem perder **R$150** simultaneamente, antes de taxas. Um hard kill em R$100 pode bloquear novas entradas depois disso; **não garante um teto absoluto de perda de R$100**. Nenhum limite selado foi alterado. A compatibilidade entre exposição permitida e perda máxima exigirá decisão explícita antes de produção.

## Pendências

- Modelo exato de fees/creator fee, taxa de rede, falhas e profundidade executável.
- Marcação executável de posições abertas para gatilhos intraposição; o replay atual só conhece entradas e saídas.
- Validação de cobertura: `gap_seconds(requested, elapsed)` do coletor usa o tempo restante da tentativa, não um intervalo observado sem conexão. Os zeros reportados não provam ausência de perdas silenciosas. Não foi alterado o coletor em execução.
- Avaliação histórica micro-fluxo deve ser revisada separadamente: compartilha a normalização, mas usa outra seleção e não recebeu este recálculo.

## Fonte

Verificação: `python3 -B -m unittest discover -s tools/p0_pumpswap -t . -p 'test_*.py'` — 75 testes; scripts documentais — 10 testes; `wiki-lint.py --strict` — 25 páginas, sem problemas. Conferidos hashes dos JSONs v2, fontes e código e a identidade `matched + missing + outlier = signals` em todos os braços. O coletor, scheduler e pré-registro mantêm os hashes do manifesto.

[Janela técnica histórica](2026-12-09-accumulation-technical.md) · [Pré-registro preservado](../../plans/2026-12-09-accumulation-campaign.md) · [Plano de cenários](../../plans/2026-12-09-portfolio-scenarios.md) · [D-005](../../DECISIONS.md).
