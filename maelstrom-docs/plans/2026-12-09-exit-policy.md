# Política de Saída — Hipóteses

**Status:** draft de pesquisa. Não é regra aprovada, não autoriza capital e não deve ser otimizada nos mesmos dados de entrada.

## Pergunta

Dado um sinal de entrada validado, qual regra de saída maximiza o retorno líquido executável sem depender de um stop que pode não preencher?

## Hipótese do fundador

“Teto de lucro alto + observação on-chain para remover o token ou continuar o copy trading.”

A direção é razoável, mas um teto fixo alto sozinho não é suficiente: se o teto não for alcançado, é preciso definir tempo, invalidação e perda máxima. Observação on-chain reage com atraso e pode gerar falso positivo; ela complementa a regra, não substitui o limite de exposicão.

## Famílias candidatas

| ID | Regra | O que testa |
|---|---|---|
| E0 | Saída fixa em 5 min | Referência da campanha atual |
| E1 | Tempo + trailing | Captura tendência sem teto fixo |
| E2 | Tempo + invalidação por liquidez/cluster | Usa observação on-chain como saída de risco |
| E3 | Take-profit alto + tempo | Testa a intuição do teto, com limite de tempo |
| E4 | Trailing + tempo + invalidação | Candidata de produção, mais complexa |

Não combinar E1–E4 em uma única execução nem escolher a melhor depois. Testar uma família primária por vez, com a mesma entrada e o mesmo universo.

## Regras transversais

- Saída não garante preenchimento; `min_out` pode reverter.
- Posição aberta no fim da janela precisa de convenção de liquidação executável.
- Parciais aumentam custo fixo e não são indicadas para R$ 100.
- Cluster/deployer vendedor é sinal de risco, não prova de drenagem.
- Liquidez e `Withdraw` devem invalidar a posição com prioridade sobre o take-profit.
- Nenhuma regra de saída pode transformar perda ilíquida em lucro contábil.

## Ordem de pesquisa

**Gate de integridade:** antes de comparar saídas, aplicar a [corrigenda de orientação/unidades](../raw/processed/2026-12-09-corrigenda-analise-acumulacao.md). A janela técnica já vista é diagnóstica; escolher saídas nela é exploração e exige validação futura separada.

1. Fechar a campanha de entrada A0/FLOW e verificar se há vantagem sobre B0.
2. Se houver, testar E0 vs E1 vs E3 em janelas separadas, sem reotimizar entrada.
3. Só depois testar E2/E4 com dados de cluster/liquidez.
4. Não implementar execução real antes de shadow, kill-switch e auditoria.

## Relação com D-005

A [política de risco](2026-12-09-risk-policy.md) fixa o limite de exposição e o kill-switch; esta página fixa apenas a hipótese de saída. D-005 não aprova nenhuma família E1–E4.
