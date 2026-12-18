# Acumulação em minutos — análise parcial W02–W08

## Conclusão principal

**Há indício de seleção melhor em A0, mas não demonstração de uma estratégia lucrativa.** A mediana modelada de A0 supera B0, B1 e FLOW nas sete janelas. A0 tem mediana positiva em 6/7, mas média aparada positiva em apenas 4/7, com perdas relevantes e saídas incertas. Os cenários conservadores de portfólio com capital limitado terminam negativos, inclusive no limite otimista de custo adicional de rede zero.

Essa conclusão usa uma campanha parcial autorizada pelo fundador, não as 12 janelas do protocolo original. Não autoriza capital, shadow operacional ou retomada de coleta.

## Escopo e preservação

- Incluídas **somente W02–W08**, sete janelas de 20 min entre 2026-12-09T20:15Z e 2026-12-11T08:35Z: 140 min observados distribuídos por cerca de 36 h.
- **1.718.939 registros**, com integridade gzip e contagem conferidas.
- W01 excluída da avaliação principal por ser coletor legado.
- W09 mantida como arquivo incompleto, sem reparo, truncamento deliberado ou uso do prefixo como janela válida.
- W10–W12 não executadas. Nenhum zero financeiro foi inventado para elas.
- Scheduler não foi reiniciado e não houve nova assinatura de stream ou envio de transação.

W09 preservada: SHA-256 `540b68bc8ecee9031e78888608dcd92f6e73a999aff28c87fe566ab66d58a5fb`.

O [escopo com hashes](2026-12-14-accumulation-partial-audit/scope.json) também preserva o manifesto original e o pré-registro. A decisão de usar apenas as sete janelas não equivale a comprovação de suficiência estatística.

## Metadados e dados elegíveis

Reutilizados os caches existentes e 371 eventos locais de criação de pool. Após isso faltavam mints de 4.831 pools. A autorização foi executada em **49 chamadas `getMultipleAccounts`**, espaçadas em 1,5 s, sem retries, com zero erros.

Nas contas consultadas foram verificados owner PumpSwap, tipo não executável, discriminador/tamanho e `context.slot`. Conflitos entre mints fariam a análise parar; não houve conflito. Caches antigos e eventos de criação são identificados pela fonte e pelos hashes, não foram consultados novamente.

- 6.781 pools distintas com swaps bem-sucedidos; nenhuma ficou sem metadados.
- 1.547.442 registros de swaps bem-sucedidos.
- Braço primário: **4.812 pools com par token/WSOL**, com 1.481.269 registros de swaps bem-sucedidos.
- 66.173 registros de outros pares ficaram fora do braço primário, conforme a regra de quote WSOL.

Os mints são usados como atributos estáticos. A consulta atual não substitui reservas, autoridades ou liquidez point-in-time. [Metadados, lotes e slots de consulta](2026-12-14-accumulation-partial-audit/metadata.json).

## Método preservado

- Warmup 5 min; carteiras com pelo menos duas compras no warmup.
- A0: duas ou mais compras na mesma carteira/pool em 120 s, zero vendas, fluxo mínimo `max(0,05 SOL, 0,1% da reserva quote)`.
- B0: compra elegível; B1: compra de carteira ativa; FLOW: fluxo comprador agregado da pool, sem identidade.
- Entrada no próximo slot observado; horizonte primário 5 min e diagnóstico de 1 min.
- Deduplicação por pool/horizonte e corte de borda.
- q=0,1 SOL na avaliação por sinal; taxas LP/protocolo dos eventos e aproximação de impacto por produto constante.
- Não foram ajustados sinal, limiares, carteira ou saída para melhorar estes resultados.

O processamento inicial excedeu o limite de tempo da ferramenta. Foi substituída a varredura repetida do histórico por agregados inteiros em janela deslizante. Cinco artefatos intermediários anteriores foram preservados e os resultados comparados: métricas e operações precificadas permaneceram iguais. Uma correção de exportação mantém as reservas da entrada mesmo quando falta saída, para não evitar artificialmente a perda de estresse por um filtro de profundidade sem dados.

## A0 por janela — horizonte primário de 5 min

Percentuais abaixo são **retornos modelados por operação**, após DEX/impacto modelados, não lucro da conta. Não incluem todos os custos de rede, tips ou eventuais taxas de criador.

| Janela | Sinais | Com retorno modelado | Mediana | Média aparada | Último estado conhecido | Sem entrada/saída |
|---|---:|---:|---:|---:|---:|---:|
| W02 | 76 | 74 | +1,9663% | −0,9258% | 6 | 2 |
| W03 | 90 | 90 | +2,3683% | +2,3479% | 8 | 0 |
| W04 | 89 | 86 | +1,8485% | +0,1652% | 15 | 3 |
| W05 | 104 | 103 | +0,2434% | −7,3304% | 13 | 1 |
| W06 | 103 | 101 | −0,2556% | −4,9047% | 12 | 2 |
| W07 | 83 | 83 | +1,3594% | +0,6763% | 16 | 0 |
| W08 | 136 | 135 | +2,9880% | +6,9984% | 16 | 1 |

- Total A0: **681 sinais**, 672 retornos modelados, dos quais 86 usam o último estado conhecido; 5 não têm entrada e 4 não têm saída posterior à entrada.
- 586 operações têm uma observação de preço após o horizonte. Isso não prova execução disponível naquele preço.
- Zero outliers A0 acima do limite absoluto 10; as perdas relevantes não foram eliminadas por esse filtro.
- Sete operações precificadas atravessam um Withdraw observado. Isso pode ser retirada parcial, não foi automaticamente chamado de rug nem convertido em perda total.
- Em W04, uma pool responde por cerca de **56,5% da soma dos retornos positivos** das operações precificadas. É concentração de ganhos, não retorno da banca.

### Comparação entre braços

| Braço | Mediana das medianas das 7 janelas | Medianas positivas | Médias aparadas positivas |
|---|---:|---:|---:|
| B0 | −0,5265% | 0/7 | 0/7 |
| B1 | −0,3990% | 0/7 | 0/7 |
| A0 | **+1,8485%** | **6/7** | **4/7** |
| FLOW | −0,0288% | 3/7 | 1/7 |

Diferença pareada da mediana por janela:

- A0−B0: maior em 7/7; mediana da diferença **+2,2883 pontos percentuais**.
- A0−B1: maior em 7/7; mediana da diferença **+2,2366 p.p.**.
- A0−FLOW: maior em 7/7; mediana da diferença **+1,7984 p.p.**.

Remover uma janela por vez não muda o sinal positivo da média dessas diferenças. Isso é diagnóstico de estabilidade local, não prova de independência, causalidade ou significância.

### Sensibilidade às saídas incertas

Se olharmos somente as 586 operações com observação após o horizonte, A0 supera B0/B1 nas sete medianas, e FLOW em seis de sete. A mediana entre janelas de A0 passa a +2,0064% e a da média aparada a +3,8635%.

**Não escolher essa versão por parecer melhor:** excluir pools sem desfecho favorece sobreviventes e pode esconder perdas. No total, 95/681 sinais A0 têm entrada/saída ausente ou último estado conhecido. Os controles têm proporções diferentes de censura, que também podem influenciar as comparações.

### Diagnóstico de 1 min

A0 tem mediana positiva em 3/7 janelas; a mediana das medianas é **−0,0818%**. Ainda supera a mediana dos controles nas sete comparações, mas não demonstra retorno absoluto típico positivo. O horizonte primário continua sendo 5 min; não foi trocado após os resultados.

## Portfólio: simultaneidade e caixa mudam a conclusão

Replay cronológico das sete janelas, com caixa compartilhado e datas UTC reais: banca R$500, posição R$50, Kmax 3, exposição R$150, reserva R$350 e pausas de D-005. O impacto é reprecificado para o tamanho de R$50, não escalado linearmente do retorno de 0,1 SOL.

**Hipóteses:** R$900/SOL apenas para conversão do tamanho; custo adicional de rede de R$0 como limite otimista e R$1,80/ciclo como cenário ilustrativo já usado. Nenhum dos dois é custo medido do bot. Taxas DEX modeladas continuam incluídas mesmo quando a rede é zero. Último estado conhecido, outliers e entrada sem saída recebem perda integral no estresse; sinal sem entrada não vira compra fictícia.

| Cenário A0 | Rede adicional/ciclo | Operações aceitas | Saldo final modelado | Resultado |
|---|---:|---:|---:|---:|
| D-005, gatilho após observar perda | R$0 | 24 | R$369,69 | **−R$130,31** |
| D-005, gatilho após observar perda | R$1,80 | 20 | R$388,25 | **−R$111,75** |
| Candidato com reserva prospectiva | R$0 | 19 | R$426,02 | **−R$73,98** |
| Candidato com reserva prospectiva | R$1,80 | 11 | R$450,65 | **−R$49,35** |

Não há paradoxo em o cenário com mais custo perder menos: custos/reservas modificam quais posições entram e quantas cabem simultaneamente. Não é o efeito isolado de aumentar fees nas mesmas operações.

Os quatro braços terminam negativos nesses quatro cenários. O candidato limita a perda modelada sob as hipóteses declaradas; não garante proteção de produção e não altera D-005. O replay ainda não tem marcação executável contínua das posições abertas nem falhas reais do nosso executor.

Os gatilhos deste replay comparam perda líquida à banca inicial, não à máxima histórica da conta. Portanto, devolução de ganhos pode produzir drawdown desde o pico maior que R$100: no A0 candidato/rede zero, o drawdown realizado modelado foi R$159,32, embora a perda final em relação aos R$500 iniciais seja R$73,98. Não confundir orçamento de perda inicial, drawdown e proteção intraposição.

As janelas também foram simuladas separadamente com banca reiniciada; esses resultados estão no JSON e **não foram somados como retorno da conta**. A correção de reservas na ausência de saída torna, por exemplo, o diagnóstico W06/A0/rede zero/D-005 −R$129,61, em vez dos −R$79,61 produzidos antes da revisão. Os totais cronológicos acima foram conferidos após a correção.

## Avaliação final

1. **Seleção relativa:** evidência preliminar favorável a investigar A0, particularmente em 5 min. Ela não depende só de uma janela, mas ainda pode depender de atividade, sobrevivência e do modelo.
2. **Lucro operacional absoluto:** não validado. As perdas de cauda, saídas incertas e cenários de capital limitado impedem converter medianas positivas em recomendação de operar.
3. **Suficiência da campanha:** sete janelas permitem esse diagnóstico; não cumprem o protocolo original de 12 nem representam sete dias/regimes independentes. Não foi fabricado um IC ou probabilidade de ruína.
4. **Conduta:** manter sem capital. Não retomar coleta por conta própria, não alterar D-005 ou escolher saídas/limiares para ressuscitar este resultado. Estudar as perdas existentes pode gerar hipóteses exploratórias, não validação automática.

A0 não foi refutado como característica de seleção nesta amostra; tampouco foi validado como estratégia lucrativa.

## Limitações adicionais

- O padrão implementado verifica compras/vendas PumpSwap; não reconcilia transferências externas nem a retenção econômica completa do AFLC.
- Ordem intrasslot, taxa de criador, fórmulas/arredondamento exatos e execução concorrente ainda não foram validados integralmente.
- A nossa ordem hipotética não altera a trajetória futura observada; impacto estimado não inclui reação de outros participantes.
- Disponibilidade local v2 não prova cobertura integral da blockchain.
- Não houve auditoria independente dos programas de proteção nem transação assinada.

## Reprodução e rastreabilidade

[Plano e registro](../../plans/2026-12-14-partial-accumulation-audit.md) · [Resumo completo](2026-12-14-accumulation-partial-audit/summary.json) · [Escopo e hashes](2026-12-14-accumulation-partial-audit/scope.json) · [Metadados](2026-12-14-accumulation-partial-audit/metadata.json).

Os 14 resultados individuais finais são `w02-h300-final.json` a `w08-h60-final.json` no mesmo diretório. Contêm registros por operação, fontes e hashes de código; intermediários anteriores à otimização foram mantidos para comparação.

```bash
python3 -B -m tools.p0_pumpswap.partial_audit \
  --out-dir maelstrom-docs/raw/processed/2026-12-14-accumulation-partial-audit \
  --reuse-analysis
```

O cache de metadados existente impede novas chamadas. Se hashes de fontes/modelo/parâmetros divergirem, a reutilização para em vez de misturar versões.

Este relatório é análise do assistente sobre dados do projeto; não é projeção do Maximus nem decisão do fundador de investir.

## Verificação

- 94 testes de código e 10 testes documentais passaram; wiki-lint estrito: 25 páginas, sem problemas.
- Conferidos os hashes dos 14 artefatos finais, dos fontes de análise, de cada janela, dos metadados e dos três arquivos preservados.
- Conferidos total de sinais, status, contabilidade de ausências/outliers, entrada em slot posterior e saídas precificadas após o horizonte.
- Revisão independente somente leitura encontrou o erro de reserva da entrada em `missing_exit`; corrigido com teste RED→GREEN e todos os artefatos finais regenerados. Não houve reotimização do sinal.
- Cache confirma exatamente 49 chamadas no total; reexecuções de cálculo não fizeram novas consultas.
