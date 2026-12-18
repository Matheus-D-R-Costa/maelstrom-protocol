# Rodada 7 — Próxima Tese Após o Micro-Fluxo

## Mensagem para enviar ao Maximus

O micro-fluxo foi concluído e auditado. O objetivo desta rodada é decidir se a rejeição é sólida e qual hipótese testar em seguida; não é pedir uma nova arquitetura.

### Resultado auditado

- 12 janelas de 60 s concluídas, 142.685 registros e 1.942 pools.
- Orientação normalizada com metadados de todas as 1.942 pools: 437 invertidas, 1.178 canônicas, 327 excluídas por não terem par WSOL/USDC.
- Harness corrigido: custo uma vez, entrada `slot+1`, deduplicação, borda e outlier; warmup 30 s, horizonte 10 s, acumulação 15 s.
- B1b bruto: mediana de **+0,0815%** por janela; 12/12 medianas positivas, mas minúsculas.
- B1b com 25 bps: **2/12** medianas positivas; mediana das janelas **−0,1685%**.
- B1b com 50 bps: **0/12** positivas; mediana **−0,4185%**.
- B1b com 100 bps: **0/12** positivas; mediana **−0,9185%**.
- B0/B1 também têm medianas brutas ~+0,085%/+0,074%; B1b **não supera os baselines**.
- `missing_forward` de B1b: 113/391 (28,9%).
- Sem capital, shadow ou transação.

Evidência: [auditoria final](../raw/processed/2026-12-09-microflow-audit.md) e [resumo](../raw/processed/2026-12-09-microflow-audit/summary.json).

### Leitura provisória

O micro-fluxo B1b parece rejeitado: o ganho bruto é menor que o custo e não há vantagem sobre B0/B1. O próximo passo não deve ser otimizar thresholds nesses mesmos dados.

### Próxima tese proposta

**Acumulação em horizonte de minutos**, não micro-fluxo:

- observar sinais de acumulação em janelas de 5–15 min;
- entrar no slot seguinte e sair em 1, 5 ou 15 min;
- comparar B1b com B0/B1 e com um sinal de fluxo persistente;
- medir taxa efetiva, impacto de tamanho e `missing_forward`;
- usar janelas independentes e de duração suficiente para o horizonte.

A pergunta é se o problema é o horizonte curto ou se a hipótese de acumulação também falha.

## Perguntas objetivas

1. **Rejeição:** os dados permitem encerrar o micro-fluxo B1b como desfavorável? Há viés de orientação, seleção, censura ou custo que ainda possa mudar essa leitura?

2. **Custo:** 25 bps é uma referência razoável para a taxa efetiva do PumpSwap? Como medir taxa e impacto sem executar ordens?

3. **Próxima tese:** acumulação em horizonte de minutos é a hipótese mais informativa depois deste resultado, ou você recomendaria fluxo/graph primeiro? Por quê?

4. **Desenho:** se for acumulação, qual duração de janela, warmup, horizonte de saída e número de janelas dão um teste minimamente honesto no orçamento atual?

5. **Unidade:** janela continua sendo a unidade correta para um horizonte de minutos? Como evitar sobreposição de posições e dependência entre sinais?

6. **Baseline:** B1b deve continuar como baseline ou ser descartado? Qual comparação substitui?

7. **Coleta:** qual o menor conjunto de dados que permite decidir entre acumulação e fluxo/graph, usando o endpoint público e sem coleta contínua?

8. **Falsificação:** o que deve ser observado para declarar a próxima tese falsificada, e não apenas “inconclusiva”?

9. **Critério de parada:** quantas janelas/erros/lacunas justificam encerrar antes do previsto?

10. **Risco:** que erro de desenho seria mais provável nesta próxima fase e como pré-registrá-lo?

## Limites

- A auditoria é evidência de engenharia, não rentabilidade.
- A taxa de 25 bps é ilustrativa; taxas e impacto reais ainda não foram medidos.
- O resultado não testa acumulação de minutos nem o grafo.
- Nenhuma decisão nova foi selada; o fundador envia esta rodada e decide o próximo passo.
