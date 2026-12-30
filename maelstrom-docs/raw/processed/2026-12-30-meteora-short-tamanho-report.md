# LP na Meteora com short em perpétuo: a porta de tamanho (D-047) — PARAR nos quatro grupos

**Data:** 2026-12-30. **Plano e regra:** [porta de tamanho](../../plans/2026-12-30-meteora-short-porta-de-tamanho.md). **Script:** [`perp_size.py`](../../../tools/meteora/perp_size.py), sem mudança desde antes da primeira consulta. **Resultado completo:** [result.json](2026-12-30-meteora-short-tamanho/result.json). **Consultas:** 139 de 442, sem bloqueio.

**Veredito pela regra: PARAR nos quatro grupos.** Nenhum paga taxa suficiente para a nossa parte chegar a US$ 20 mil por mês ficando com até 25% delas. Isso encerra o item 2 da lista fechada da Meteora.

**Um ponto fica exposto:** a regra trata cada grupo sozinho. Somados, SOL/USDC, TOKEN/USDC e TOKEN/SOL caberiam. Ver [abaixo](#o-que-a-regra-não-previa-a-soma).

## Resultado
| Grupo | Pools | Ativos | Taxas dos LPs em novembro | Nossa parte | Precisaria sobrar | Limite | Veredito |
|---|---|---|---|---|---|---|---|
| **A. Amostra antiga** | — | 5 | US$ 11 | US$ 1 | impossível | 25% | **PARAR** |
| **B. SOL/USDC** | 26 | 1 | US$ 406 mil | US$ 41 mil | **49%** | 25% | **PARAR** |
| **C. TOKEN/USDC** | 59 | 24 | US$ 335 mil | US$ 29 mil | **69%** | 25% | **PARAR** |
| **D. TOKEN/SOL** | 52 | 24 | US$ 483 mil | US$ 47 mil | **43%** | 25% | **PARAR** |

O mínimo era US$ 800 mil por mês em taxas. O melhor grupo chegou a 60% disso.

**Comparação:** antes de qualquer proteção, a amostra antiga ficou com 20% das taxas. Aqui seria preciso ficar com 43% ou mais, depois de LVR, funding e ajustes.

## O que aprendemos
- **A amostra antiga não tem como ser protegida.** Só 5 das 529 moedas de novembro têm perpétuo ligado, com 0,03% dos depósitos e quase nenhuma taxa. São moedas novas demais.
- **Onde há perpétuo, há pouca taxa.** Nas últimas 24 horas, os pools ligados a um perpétuo pagaram US$ 38 mil dos US$ 182 mil de todos os pools com TVL de US$ 10 mil ou mais, cerca de 21%.
- **TVL alto engana.** TOKEN/USDC tem o maior TVL dos três, US$ 23 milhões, e as menores taxas.
- **O pressuposto de "ordens de grandeza" não se confirmou.** SOL/USDC na Meteora tem US$ 8,8 milhões de TVL.

## Informativos
| Grupo | Capital necessário | Retorno mensal exigido | Sem o maior ativo | Sem o maior pool | Taxas das últimas 24 h ÷ dia médio de novembro |
|---|---|---|---|---|---|
| B | US$ 1,17 milhão | 1,7% | — | 98% | 0,68 |
| C | US$ 1,77 milhão | 1,1% | 89% (sem HYPE) | 86% | 0,95 |
| D | US$ 1,20 milhão | 1,7% | 63% (sem HYPE) | 52% | 1,12 |

As colunas "sem o maior" mostram quanto das taxas precisaria sobrar.

## O que a regra não previa: a soma
Um Vault poderia operar B, C e D ao mesmo tempo. O plano dizia que os grupos não se somam, então isto **não muda o veredito**. Foi calculado depois de ver o resultado:

- **Precisaria sobrar 16% a 18% das taxas,** abaixo do limite de 25%.
- **Capital:** cerca de US$ 4 milhões, em 137 pools, com 10% de cada um.
- **Retorno na régua:** 0,5% ao mês, perto de 6% ao ano. A [D-016](../../DECISIONS.md) encerrou o carry de funding com 5,9% ao ano, por não pagar o risco operacional.
- **Concentração:** 5 pools pagam 45% das taxas. Sem eles, precisaria sobrar 29%.

**Fatia maior também mudaria a conta:** com 20% dos pools, seria preciso sobrar cerca de 22% em SOL/USDC e 20% em TOKEN/SOL. Os 10% foram fixados antes e já supõem posição dominante para quem começa.

**O agente não recomenda reabrir por essa via.** Seria trocar a regra depois do resultado, para uma versão que exige muito mais capital e só chega à régua com retorno já recusado.

## Conferência
- **Código separado:** taxas, nossa parte e fração necessária iguais nos grupos B, C e D. O grupo A não foi refeito por outro código, mas tem um teto independente: todos os pools TOKEN/SOL com perpétuo, de todos os LPs, pagaram menos que os US$ 800 mil exigidos.
- **Dados:** 100% do TVL dos grupos com histórico lido, 30 dias em todos os 137 pools; nenhuma falha.
- **Posições abertas em BTC:** US$ 2,6 bilhões, dentro da faixa prevista.
- **Taxa do protocolo:** os dados não esclareceram se `fees` já a exclui. Se excluir, os números seriam 44%, 62% e 38%; o veredito é o mesmo.
- **Ligações perdidas:** nenhuma relevante. Ficaram de fora um pool de MET e um de PENGU, com preço defasado e taxa zero nas últimas 24 horas, e pares entre dois tokens, de taxa pequena.
- **Erro corrigido antes da coleta:** o endereço da USDC estava errado na primeira versão do script e teria zerado B e C. Foi corrigido pela página da Circle, com teste e trava, antes da publicação.
- 13 testes.

## Limites
- **Só pools com TVL de US$ 10 mil ou mais hoje.** Pools esvaziados desde novembro não aparecem.
- **Só Meteora DLMM e só Hyperliquid.** Nada aqui vale para outras corretoras ou para os outros produtos da Meteora.
- **Não mede lucro.** LVR, funding e custo de ajuste não foram calculados.

## Recomendação do agente
1. **Aceitar o PARAR** e encerrar o item 2.
2. **Resta um item: taxa dinâmica.** A expectativa é baixa: na [D-046](2026-12-30-meteora-mecanica-report.md), a vantagem em taxas das vencedoras sumiu por SOL e por hora. Se for testado, deve começar pelos dados em disco. Se falhar, a Meteora se encerra, como combinado.
