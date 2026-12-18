# Maximus — Rodada 6 (síntese)

## Proveniência e limites

Registro por síntese elaborado pelo assistente em 2026-12-08 a partir da resposta da Rodada 6 colada pelo fundador no chat. **Não é transcrição literal.** As propostas são de Maximus; nenhuma foi selada como decisão do fundador. A Rodada 6 revisou o protocolo e o harness; ela não é evidência empírica.

## Correções materiais

- **Custo duplo:** o harness subtraía `2 × fee_bps`; os resultados rotulados como 100 bps usavam 200 bps. O código e os números foram corrigidos em [auditoria corretiva](2026-12-08-corrected-audit.md).
- **Orientação da pool:** `base_mint` pode ser WSOL e `quote_mint` o token; sem normalizar, um Buy pode virar Sell na leitura. O harness agora aceita metadados, mas a coleta em massa de metadados foi evitada por restrição de rede.
- **Ordem intrasslot:** sem `tx_index`, não se sabe se a compra do sinal ocorreu antes da decisão; a entrada deve exigir slot subsequente (`signal.slot + 1`).
- **Censura:** `missing_forward` deve incluir ausência de evento futuro, pool drenada, fim de janela e falha de coleta; a taxa observada de 29–42,5% não é ruído desprezível.
- **Sinais sobrepostos:** B1b dispara múltiplas vezes na mesma pool; tratar cada disparo como independente infla a amostra. Deduplicar e avaliar portfólio sem sobreposição.
- **Seleção de janela:** 60 s de janela com warmup de 30 s e horizonte de 10 s deixa apenas ~20 s avaliáveis; a janela é a unidade, não o trade.
- **8/12:** sob hipótese nula de 50%, P(≥8 de 12) ≈ 19,4%; não é gate suficiente.
- **Outlier:** W3 tinha retorno de 15.996× no pool `HcgNUFfKApzjgVv5RYNqhuasfuBSMrAfkJRSspvssa6o`, com `pool_base_reserves=2` na saída; é artefato de pool extrema/drenagem e exige piso, auditoria e exclusão explícita.
- **Custos:** usar taxas efetivas dos eventos, impacto de `q`, taxa de rede e prioridade; 100 bps é apenas estresse, não estimativa. A meta de 0,25% foi questionada como arbitrária.
- **Dados:** o plano gratuito tem limites de chamadas, histórico e confiabilidade; nenhum provedor pago foi autorizado.

## Recomendações

- medir retorno líquido, média aparada, mediana, cauda, `missing_forward`, concentração e diferença pareada `B1b − B0/B1`;
- unidade de evidência por janela, com análise de sensibilidade e Leave-One-Out em janela, pool e carteira;
- normalizar orientação antes de concluir qualquer coisa sobre B1b;
- testar horizonte de minutos separadamente da tese de acumulação;
- não promover B1b a capital real com os dados atuais.

## Decisões ainda abertas

Horizonte da tese, MESE, moeda de aprovação, orçamento de governança, conta/chave gratuita e tolerância a lacunas continuam pendentes. A resposta não foi tratada como decisão selada.
