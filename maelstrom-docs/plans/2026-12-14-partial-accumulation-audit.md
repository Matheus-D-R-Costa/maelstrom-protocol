# Análise parcial da acumulação — W02 a W08

## Escopo autorizado

O fundador determinou em 2026-12-14 usar W02–W08, preservar W09 como incompleta e não retomar a campanha. Autorizou uma consulta única, cacheada e espaçada de aproximadamente 49 chamadas para mints faltantes. Não autoriza capital ou altera D-005.

## Regras preservadas

- Excluir W01 da avaliação principal (coletor legado), W09 incompleta e W10–W12 não executadas.
- Não reparar, apagar nem usar o prefixo da W09 como janela válida.
- Preservar hashes de W09, manifesto original e pré-registro.
- Warmup 300 s, acumulação 120 s, dois lotes, fluxo mínimo `max(0,05 SOL, 10 bps da reserva quote)`, quote WSOL.
- Saída primária 300 s; 60 s somente diagnóstico; q=0,1 SOL; taxas do evento LP/protocolo e aproximação de produto constante corrigida.
- Nenhum ajuste de sinal escolhido por resultado desta amostra.

## Etapas

1. Inventariar integridade/contagens das sete janelas, reutilizar os caches de mints e os CreatePoolEvent locais. Conflitos de mints fazem a análise parar.
2. Consultar somente as pools restantes, lotes de até 100, pausa de 1,5 s, máximo 49 chamadas, sem retries. Parar a rede no primeiro erro de lote; registrar dados indisponíveis. Validar owner, tipo de conta, discriminador e context.slot. O cache novo é gravado a cada lote e reaproveitado sem novas consultas.
3. Executar `accumulation_harness.build` sem alterar seus parâmetros e guardar operações individuais por braço/janela/horizonte.
4. Mostrar métricas incluindo `last_known` e, separadamente, somente saídas precificadas após o horizonte. Relatar missing, outliers, concentração e operações com Withdraw observado; Withdraw parcial não é automaticamente perda total.
5. Comparar A0−B0, A0−B1 e A0−FLOW por janela, com diferenças e leave-one-window-out. Sete janelas não são sete dias independentes; não concluir significância a partir de milhares de trades.
6. Mostrar portfólio cronológico com caixa compartilhado e dias UTC reais, além de janelas com banca reiniciada como diagnóstico distinto. R$900/SOL e R$1,80/ciclo continuam hipóteses explícitas, não câmbio ou fee medidos. Comparar D-005 e cenário candidato de reserva prospectiva sem promover nenhum a produção.
7. Registrar relatório parcial e conclusão limitada aos dados disponíveis. O desenho original tinha 12 janelas; essa falta não será apagada nem preenchida com zeros.

## Artefatos

- Executor reproduzível: `tools/p0_pumpswap/partial_audit.py`.
- Diretório: `maelstrom-docs/raw/processed/2026-12-14-accumulation-partial-audit/`.
- Arquivos: `scope.json`, `metadata.json`, `w02-h300-final.json` a `w08-h60-final.json`, `summary.json`. Intermediários `*-v2.json` anteriores à otimização foram preservados.
- Relatório: `maelstrom-docs/raw/processed/2026-12-14-accumulation-partial-audit.md`.

## Registro de execução

Ruling: execução direta neste workspace, sem Git/commits ou retomada de processos — este projeto não é repositório Git e o fundador pediu análise do que já existe.

Ruling: dados de pool consultados hoje servem somente para os mints estáticos; não substituem liquidez, autoridades ou estado point-in-time. Contas indisponíveis permanecem desconhecidas — excluí-las silenciosamente criaria viés.

Ruling: substituir a soma repetida de históricos por agregados inteiros em deque, sem alterar o sinal — o primeiro processamento atingiu o limite de 300 s da ferramenta; cinco resultados anteriores permitem conferir equivalência. Se a otimização estiver errada, contaminará sinais; testes de borda/expiração e comparação dos artefatos conferem o risco.

Ruling: incluir custo adicional de rede zero como limite otimista, ao lado dos R$1,80 hipotéticos já usados — não escolher custo por lucro, nem tratá-lo como medido. A mudança de custo pode alterar quais entradas cabem; não interpretar a comparação como efeito causal isolado de fee.

Task 1: complete — sete janelas íntegras, 1.718.939 registros e hashes de preservação gravados em `scope.json`.

Task 2: complete — 4.831 pools consultadas em 49 chamadas espaçadas, zero erros; nenhuma pool dos swaps bem-sucedidos ficou sem mints. Reexecuções reaproveitaram `metadata.json` sem novas consultas.

Task 3: complete — 14 resultados finais, comparações por janela, saída precificada versus stale, concentração e cenários de portfólio cronológicos gerados em `summary.json`.

Final review: revisão independente somente leitura identificou reservas de entrada ausentes em `missing_exit`, que faziam o cenário evitar perda de estresse no filtro de profundidade. Correção no exportador, teste de regressão RED→GREEN e regeneração de todos os artefatos. A revisão não pediu mudanças nos parâmetros do experimento. Campos novos de reserva de entrada são a única exceção na comparação com operações intermediárias sem saída; sinais e retornos permaneceram idênticos.

Task 4: complete — relatório parcial, D-006, wiki e histórico atualizados. Verificação final: 94 testes de código, 10 documentais, wiki-lint estrito com 25 páginas sem problemas. Quatorze artefatos e hashes de fontes/metadados/janelas/arquivos preservados conferidos. Total de chamadas continua 49.

## Fonte

[Pré-registro original](2026-12-09-accumulation-campaign.md) · [Corrigenda de unidades](../raw/processed/2026-12-09-corrigenda-analise-acumulacao.md) · [Cenários de risco](2026-12-09-portfolio-scenarios.md) · [D-005](../DECISIONS.md).
