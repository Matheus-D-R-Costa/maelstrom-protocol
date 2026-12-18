# Diagnóstico inicial — execução e perdas W02–W08

## Escopo

Auditoria offline iniciada por pedido do fundador antes de ele apresentar três carteiras candidatas. Foram usados apenas os sete conjuntos W02–W08 já aprovados, resultados por sinal e as três comparações de reservas com vaults arquivadas. Não houve novas consultas RPC, transações ou retomada da coleta. O [artefato reproduzível](2026-12-14-execution-loss-audit-v2.json) registra hashes das entradas e do código `tools/p0_pumpswap/execution_audit.py`.

## Perdas precificadas de A0

No horizonte de cinco minutos e q modelado de 0,1 SOL:

| Estado | Quantidade |
|---|---:|
| Retorno negativo com evento de saída após o horizonte | 222 |
| Retorno não negativo com evento de saída após o horizonte | 364 |
| Último estado conhecido antes do horizonte | 86 |
| Sem entrada | 5 |
| Sem saída depois da entrada | 4 |

Dos 222 retornos negativos precificados, 86 são ≤ −10% e 20 são ≤ −50%. A mediana dos negativos é −5,61%; a mediana dos 364 não negativos é +8,44%. Esses números usam o modelo DEX aproximado e **não são perdas ou lucros reais**. As categorias censuradas não foram apagadas nem chamadas de perda observada.

Os 20 piores retornos modelados estão no JSON com pool, assinatura, slots, reservas e taxas para investigação. Uma queda modelada não prova rug, nem identifica se a causa foi venda de criador, drenagem, fluxo agregado, atraso ou erro no simulador.

## Comparação da curva com os próprios eventos

Para cada evento nativo, foi comparado o `quote_amount` decodificado com a curva simples `Q × base_out/(B − base_out)` no Buy e `Q × base_in/(B + base_in)` no Sell, usando as reservas do evento. É uma comparação em ponto flutuante e **não é validação independente da transação**, nem teste de arredondamento inteiro ou da posição real do seguidor.

- 793.693 Sell de corpo 441 bytes: erro relativo absoluto mediano próximo de zero, mas apenas 564.274 ficaram a até 0,1% da aproximação.
- 252.033 Buy de 489 bytes: erro relativo absoluto mediano próximo de zero; 170.345 ficaram a até 0,1%.
- 339.005 Buy de 504 bytes: mediana de erro de ~0,299%; em todos, `quote_amount` decodificado é igual ao limite `bounded_quote_amount`.
- 128.915 Buy de 507 bytes: mediana de erro ~7,58%; novamente o `quote_amount` decodificado é igual ao limite.
- 22.824 Buy de 492 bytes: mediana de erro ~12,43%.

Isso é heterogeneidade material que exige verificar instrução/evento, versão e semântica dos campos contra dados primários. Não se pode inferir apenas dessa identidade que o evento seja falso ou que toda divergência seja erro de decodificação: limites, variantes, estado efetivo e hipótese de curva podem diferir.

Nas três compras cuja reserva do evento foi previamente comparada às vaults, a aproximação de quote bruto divergiu ~7,26%, ~0,62% e ~9,82% do campo `quote_amount`, respectivamente. As vaults confirmaram **saldos de reserva pré-transação**, não quantidades efetivamente pagas/recebidas nem a fórmula de swap; não há validação independente equivalente de vendas nesse conjunto de três.

## Resíduo de taxas

Entre eventos em que as identidades parciais de LP se aplicam, há valores de usuário não explicados apenas por LP/protocolo: 228.984 Sell e 85.380 Buy de 489 bytes com resíduo positivo; 22.271 dos 22.824 Buy de 492 bytes também têm resíduo positivo, com mediana ~95 bps do `quote_amount` neste grupo. São **resíduos observados**, não prova de que cada um seja taxa de criador. A versão atual do decoder não fornece todas as variáveis necessárias para identificar sua causa.

O [IDL público atual do PumpSwap](https://github.com/pump-fun/pump-public-docs/blob/main/idl/pump_amm.json) descreve campos adicionais de creator fee em eventos, e a [documentação oficial](https://github.com/pump-fun/pump-public-docs/blob/main/docs/PUMP_SWAP_README.md) descreve reservas quote efetivas. São referências atuais, não prova de layout ou estado em cada transação histórica das sete janelas.

## Conclusão e próximo gate

Não podemos afirmar que o modelo reproduz fielmente valores pagos/recebidos; os cenários de rentabilidade anteriores seguem **exploratórios**, não um cálculo auditado de PnL executável. O sinal relativo A0 também não é automaticamente invalidado por esta comparação; é necessário refazer a análise quando o modelo estiver validado.

Próximo gate: conservar amostras de transações completas com logs, instruções e pre/post balances, cobrindo orientações e formatos, e verificar valores brutos/líquidos, fees de criador e arredondamentos contra uma versão identificada do programa/IDL. Como os logs brutos de compra não foram preservados no JSON de eventos desta campanha, disponibilidade e custo de histórico externo precisam ser avaliados separadamente. Não coletar nem reabrir a campanha D-006 sem pedido explícito.
