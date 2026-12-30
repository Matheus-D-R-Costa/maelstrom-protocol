# Liquity V2: porta de tamanho (D-051), relatório

**Resultado formal: INCONCLUSIVO, por falta de dados.** A coleta parou num HTTP 403 com 15 das 20 consultas. Com o que veio, a estimativa favorável é de **US$ 0,26 milhão por mês**, contra US$ 1 milhão exigido. Alcançar o corte é muito improvável.

[Plano e regra](../../plans/2026-12-30-liquity-porta-tamanho.md) · Dados: [`raw.json`](2026-12-30-liquity/raw.json), [`bound.json`](2026-12-30-liquity/bound.json)

## O que os dados mostram
Oito das 13 fotos: sete de 02/07 a 01/10 e a final, de 30/12.

| | 02/07 | 01/10 | 30/12 |
|---|---:|---:|---:|
| BOLD em circulação | US$ 30,6 mi | US$ 37,4 mi | **US$ 19,6 mi** |
| Nos Stability Pools | US$ 19,1 mi | US$ 20,9 mi | US$ 12,7 mi |
| Juro médio dos devedores | 3,4% | 3,5% | 1,7% |

- **Primeiros 90 dias:** cerca de US$ 0,12 milhão por mês em juros e nenhuma liquidação nos pools.
- **Últimos 90 dias:** houve liquidação grande. No ramo WETH, um depósito parado teria perdido cerca de **90%** do BOLD, trocado por ETH. Sem os registros, não sei as datas nem o ganho exato.

## Por que o corte é improvável
A estimativa usa hipóteses a favor da ideia:

- **Dívida absorvida:** até US$ 17,8 milhões, com o maior depósito visto em cada pool. A multa paga ao pool é de 5% no código oficial, o que dá US$ 0,89 milhão.
- **Juros dos últimos 90 dias:** US$ 0,33 milhão, com o maior volume de BOLD e a maior taxa vistos.
- **O que faltaria:** absorver cerca de **US$ 106 milhões**. O depósito no ramo WETH teria de chegar a uns US$ 46 milhões; o maior visto foi US$ 7,8 milhões.

**Não é prova.** Não há foto entre 01/10 e 30/12, então um pico curto de depósitos ficaria invisível. A multa também foi lida no código, não no contrato implantado.

## O que saiu do plano
- **Falhas do nó:** três esperas esgotadas e dois erros 504. As consultas perdidas contaram no teto.
- **Mudanças durante a coleta:** intervalo de 1 para 10 segundos, espera de 30 para 90 segundos e limites dos meses antes das fotos do meio. A regra e o teto não mudaram.
- **Consultas depois de já ser INCONCLUSIVO:** com 12 usadas, não dava mais para completar o plano. Fiz mais três, dentro do teto, para saber se passar ainda era possível.
- **Bloqueio:** o Blockscout recusou o primeiro pedido de liquidações com 403. Parei ali, sem tentar outro servidor.
- **A conta de improbabilidade foi escrita depois de ver os dados.** Serve de diagnóstico e não vira veredito.
- **A conferência separada ficou parcial:** ela refez os juros dos primeiros 90 dias. As liquidações ficaram sem conferência.

## Leitura
Mesmo que passasse, faltaria provar ganho acima do depósito direto, que é gratuito. Recomendo não gastar mais consultas e encerrar como não perseguida, mantendo o registro formal de INCONCLUSIVO. A decisão é do fundador.
