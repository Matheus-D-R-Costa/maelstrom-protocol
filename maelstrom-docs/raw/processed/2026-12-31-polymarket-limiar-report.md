# Bilhetes de preço de cripto na Polymarket: resultado da porta de tamanho (D-060)

**Data:** 2026-12-31. **Plano:** [regra publicada antes da coleta](../../plans/2026-12-31-polymarket-limiar-tamanho.md). Nenhum retorno ou preço foi medido.

> **Correção (31/12):** o volume desta página está em **contratos, não em dólares**. A [etapa seguinte](2026-12-31-polymarket-bilhetes-report.md) confirmou isso e deu **PARAR**.

## Veredito: PASSA
Os contratos "acima ou abaixo de X" com 1 dia ou mais somaram **de US$ 45 a 61 milhões por mês**. O corte era US$ 1,7 milhão.

**Eu tinha suspeitado que o mercado sumira. Estava errado.** A lista da D-025 só via contratos acima de US$ 500 mil, e quase nenhum chega mais a esse tamanho. O volume se espalhou por contratos menores.

## O mapa
Volume em milhões de dólares, no mês em que o contrato termina. BTC, ETH e SOL.

| Mês | "Acima de X", todos | "Acima de X", 1 dia ou mais | "Tocar em X" | "Entre X e Y" |
|---|---:|---:|---:|---:|
| Setembro | 61,6 | **60,8** | 57,4 | 5,3 |
| Outubro | 52,4 | **51,4** | 56,3 | 5,8 |
| Novembro | 46,5 | **45,0** | 67,9 | 6,6 |

- **"Tocar em X" também está vivo,** do mesmo tamanho. Os contratos mensais terminam na virada do mês, então os de agosto aparecem em setembro, e assim por diante.
- **Dezembro não veio.** O servidor deu erro 500 duas vezes, e o script parou como previsto. Não insisti.

## O que ajuda e o que preocupa
- **O produto é padronizado:** cerca de 1.200 contratos por mês, listados uns 7 dias antes, com vários valores de X por data.
- **BTC é quase 80% do volume;** ETH, perto de 20%; SOL, cerca de 1%.
- **Os contratos são pequenos.** Uns 45 mil dólares em média. De 170 a 215 por mês passam de US$ 100 mil e concentram de 62% a 71% do volume.
- **O volume caiu 26%** de setembro a novembro nos contratos de 1 dia ou mais.
- **Os de hora marcada não contam:** são 26 mil por mês e somam só de US$ 0,8 a 1,5 milhão.

## O que ainda não sabemos
1. **Quanto disso está nos bilhetes de até 15 centavos.** O motor precisa de US$ 1,7 milhão, ou cerca de 4% do volume de novembro.
2. **Se eles estão caros** contra as opções na mesma hora. É a pergunta que decide.
3. **Quando o volume acontece.** Se for quase todo no último dia, o hedge fica caro.
4. **O que o campo de volume conta.** Se for US$ 1 por contrato, e não o valor pago, um bilhete de 8 centavos vale 12 vezes menos do que parece. **Atualização no mesmo dia:** a [documentação](https://docs.polymarket.com/api-reference/markets/get-live-volume-for-an-event.md) diz que a API de dados conta em contratos. Se este campo for igual, os valores em dólar desta página são contratos, e a folga pode sumir. O veredito da regra não muda; a próxima etapa mede isso.

## Conferência
- **66 consultas** de 100. Uma foi recusada por falta de um cabeçalho de compressão, corrigido antes de ver qualquer volume. Nenhum 401, 403 ou 429.
- **Cobertura de 100%:** os 71 mercados grandes já conhecidos reapareceram.
- **Conta refeita por outro código:** "acima" e "tocar" bateram nos três meses. A faixa diferiu em até 20 contratos por mês, com volume desprezível.
- **Dados:** [`report.json`](2026-12-31-polymarket-limiar/report.json). O bruto fica fora do git.
- D-050, D-058, v5b, v6 e gravador intocados.

## Próximo passo sugerido
Um plano que compare, na mesma hora, o preço do bilhete com o das opções da Deribit. A fonte gratuita seria a mesma do [teste de cinco anos](../../plans/2026-12-31-opcoes-btc-cinco-anos.md): o dia 1º de cada mês. **Exige aprovação própria.** [Plano](../../plans/2026-12-31-polymarket-bilhetes-contra-opcoes.md).
