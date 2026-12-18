# Preparação de portfólio e cenários de risco

## Estado

Exportação individual e simulador exploratório implementados. Monte Carlo econômico da campanha aguarda fontes distintas e validação do modelo. Não é proteção de produção nem autorização de capital.

## Contrato de entrada

JSONs do `accumulation_harness` com `analysis_version: orientation-units-v2`, hashes de fontes/código e `classes.<braço>.trades`.

Campos por operação: assinatura, carteira, pool, instante/slot de sinal, fluxo acumulado e limiar, entrada, saída, alvo temporal, reservas nativas normalizadas, taxas em bps, notional e retorno modelado. Ausências e outliers têm status próprio. Não misturar versões nem repetir a mesma fonte como se fosse observação independente.

## Replay

- D-005: R$500 de banca, R$50/posição, Kmax 3, R$150 de exposição, reserva R$350, pausa diária R$50 e hard kill R$100.
- Ordenar entradas/saídas; reservar capital até o horizonte, mesmo se o preço final for anterior por `last_known`.
- Câmbio BRL/SOL e custo de rede são entradas obrigatórias, nunca inferidos do lucro desejado.
- Tips, tentativas falhas e setup/rent em risco têm entradas próprias: `--tips-brl`, `--failed-attempt-cost-brl`, `--account-setup-cost-brl`. Os custos agregados de falhas/setup são cobrados na entrada; não se presume restituição de rent. Zero é hipótese do cenário, não evidência de ausência de custo.
- Reprecificar produto constante para o tamanho simulado, sem escalar linearmente o retorno de 0,1 SOL.
- Rejeitar sobreposição na mesma pool, falta de caixa e excesso de posições.
- Pausa diária permanece acionada até o dia UTC seguinte; hard kill permanece acionado no restante da trajetória.
- O limite de 1% da reserva quote é apenas proxy de profundidade; não comprova o requisito de execução de D-005.
- No cenário conservador, `missing_exit`, `last_known` e outliers têm perda integral. Sinais sem entrada permanecem no registro, sem compra fictícia.

O replay não possui preços executáveis a cada instante de posição aberta. Portanto a pausa financeira é simplificada e não comprova a proteção intradiária prevista pela política.

## Bootstrap por blocos

Reamostrar blocos contíguos de duas janelas, preservando operações simultâneas e ordem dentro de cada janela. Seed fixa para reprodução. Não reamostrar trades como i.i.d. nem misturar braços na mesma trajetória.

A CLI exige no mínimo três fontes distintas para bootstrap. Essa trava é de integridade, não suficiência estatística. Com 12 janelas curtas em poucos dias, as frequências serão cenários condicionais; não publicar como probabilidade real de ruína ou IC de longo prazo.

Exemplo de replay ilustrativo (o câmbio e a rede abaixo são hipóteses, não valores medidos):

```bash
python3 -B -m tools.p0_pumpswap.risk_scenarios \
  --input maelstrom-docs/raw/processed/2026-12-09-accumulation-technical/technical-15m-h300-v2.json \
  --brl-per-sol 900 --network-cost-brl 1.8 \
  --out /tmp/opencode/risk-scenario.json
```

Após validar janelas distintas em ordem cronológica, adicionar `--input` por janela e `--paths 1000`. Não usar o diagnóstico de 1 min e o de 5 min da mesma fonte como janelas diferentes.

## Critérios de verificação

Os testes cobrem custos cobrados uma vez por lado, caixa, Kmax, mesma pool, pausa diária sem reativação no mesmo dia, reset UTC, hard kill, entradas inválidas, reprodução por seed e retenção de capital em saídas stale.

Um teste de choque conjunto demonstra que três perdas de R$50 ultrapassam o gatilho de R$100. Isso deve ser resolvido por decisão do fundador antes de capital, sem alterar D-005 silenciosamente.

### Cenário candidato de reserva prospectiva

Adicionar `--enforce-loss-budget` ao replay testa uma condição pré-compra: se todo o capital aberto virar zero, com nova posição e custos pendentes, a perda líquida projetada deve continuar ≤ R$100. A opção não muda o replay de referência nem D-005. Dois notional de R$50 já esgotam o orçamento antes de taxas; com custos positivos pode caber apenas uma posição inicialmente. Qualquer garantia depende das hipóteses de custos e da ausência de perdas externas à posição (custódia/programas, por exemplo).

### Auditoria de custos sem novas chamadas

`tools/p0_pumpswap/cost_audit.py` lê `enrichment.samples` dos relatórios P0 existentes e separa sucesso, falha e indisponibilidade, com deduplicação por assinatura. Não estima custos do bot nem reconcilia round trips. Ver [relatório técnico](../raw/processed/2026-12-09-gap-cost-risk-adjustments.md).

## Saídas alternativas

A [política de saída](2026-12-09-exit-policy.md) permanece uma especificação. Nenhum trailing ou take-profit foi calibrado na janela técnica. Para compará-los, será necessário usar trajetórias e os mesmos instantes de entrada, registrar disponibilidade temporal de cada observação e avaliar em dados futuros separados.

## Fonte

[Corrigenda](../raw/processed/2026-12-09-corrigenda-analise-acumulacao.md) · [Política D-005](2026-12-09-risk-policy.md) · [Protocolo estatístico](../wiki/protocolo-estatistico.md).
