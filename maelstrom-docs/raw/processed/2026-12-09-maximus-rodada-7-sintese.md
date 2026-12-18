# Maximus — Rodada 7 (síntese)

## Proveniência e limites

Registro por síntese elaborado pelo assistente em 2026-12-09 a partir da resposta da Rodada 7 colada pelo fundador no chat. **Não é transcrição literal.** As propostas são de Maximus; nenhuma nova decisão foi selada. A resposta revisa o resultado do micro-fluxo e o desenho da próxima campanha.

## 1. Rejeição do micro-fluxo

Maximus considera o micro-fluxo B1b (15 s de acumulação / 10 s de horizonte) **desfavoravelmente encerrado**. O bruto de ~8,15 bps é idêntico a B0/B1; o `missing_forward` de 28,9% e a ordem intrasslot não salvam a leitura. Não otimizar nesses dados.

## 2. Custo real

- **25 bps é um lado, não round trip.** O round trip parte de ~50 bps ou mais, antes de impacto, slippage e prioridade.
- A taxa efetiva deve ser extraída dos próprios `BuyEvent`/`SellEvent` (`lp_fee`, `protocol_fee`, bases).
- O impacto de `q` deve usar produto constante e reservas pré-trade.
- A taxa de rede pode vir de `meta.fee`/prioridade em transações bem-sucedidas.

## 3. Próxima tese

Testar **acumulação em horizonte de minutos primeiro**, mantendo o grafo fora. Usar **AFLC/A0**, não um B1b estendido: ≥2 compras, zero vendas, `F_quote` mínimo na janela. O endpoint público suporta swaps, mas não enriquecimento por carteira sem 429.

## 4. Desenho proposto

- 12 janelas de 15–20 min, warmup 5 min, horizonte primário 5 min, secundário 1 min; 15 min fora.
- 12 janelas em 3–4 dias e 4 faixas UTC.
- Janela independente como unidade.
- Uma posição por pool; limite de sinais simultâneos por carteira; corte de borda; `missing_forward` conservador.
- Braços: B0, B1, fluxo agregado da pool e A0.

## 5. Coleta e falsificação

- As 12 janelas de 15–20 min são o mínimo para decidir A0 vs fluxo vs B0/B1.
- Grafo só depois, com micro-amostra de transferências.
- Falsificação: A0 não paga taxa real; ou não supera B0/fluxo; ou líquido negativo com IC ≤ 0.
- Parada técnica: 3/12 janelas com gap acima do teto; não parar por resultado.
- Maior risco: data snooping e viés de sobrevivência em `missing_forward`.
- Pré-registrar calendário, horizonte, A0/fluxo, regra de missing, teto de gap e hash do código.

## Decisões reservadas

Encerrar formalmente o micro-fluxo, aprovar a campanha, definir o teto de gap e autorizar uma janela técnica de 15–20 min antes das 12. Nenhuma decisão selada nova foi criada nesta síntese.
