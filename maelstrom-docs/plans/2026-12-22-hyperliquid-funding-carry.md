# Carry de funding delta-neutro na Hyperliquid: teste kill-fast offline

**Status:** **encerrado** por [D-016](../DECISIONS.md); executado em 2026-12-22, **veredito PARAR** ([relatório](../raw/processed/2026-12-22-hyperliquid-funding-carry-report.md)). Plano pedido pelo fundador em 2026-12-22 depois de D-015, com regras fixadas **antes** de rodar a análise. Usa **somente** os arquivos `data-*.json` já salvos em [2026-12-22-hyperliquid-bloco2-stage-a/](../raw/processed/2026-12-22-hyperliquid-bloco2-stage-a/): **zero consultas à API**, sem tocar na OCI (v5b e v6 intactas). Continua dentro de D-009: papel, R$ 0, sem capital, ordens nem bot.

## Pergunta
Ficar comprado no spot e vendido no perp da mesma moeda, recebendo o *funding* quando ele é positivo e pagando quando é negativo, rende o bastante sobre o **capital total** para justificar investigar a liquidez real do spot e o risco de *basis*?

## Dados e janela
- *Funding* horário (`fundingHistory`) das 10 moedas: BTC, ETH, HYPE, ZEC, SOL, ONDO, NEAR, INIT, XRP, WLD. São 5.000 horas até 2026-12-22 17:00 UTC.
- **Janela de avaliação:** começa depois das primeiras 72 h, que servem de aquecimento para as médias passadas, e é a mesma para todas as variantes.
- **Metades:** divisão da janela pelo ponto médio do calendário.

## Simulação
- **Posição:** delta-neutra, com o mesmo nocional nas duas pernas. O preço cancela.
- **Receita:** por hora posicionada, a taxa de *funding* sobre o nocional (positiva recebe, negativa paga).
- **Nocional constante:** o custo de reequilibrar as pernas quando o preço anda não é simulado.
- **Retorno anualizado simples:** retorno líquido sobre o nocional × 8.760 ÷ horas da janela, sem juros compostos.
- **Retorno sobre o capital total** = retorno sobre o nocional × eficiência de capital:
  - **conservador 0,50×:** 50% no spot e 50% de margem do perp a 1×;
  - **moderado 0,67×:** spot mais margem do perp a 2×.
- **Custos de giro**, sobre o nocional, por ida e volta completa (abre spot e perp, fecha spot e perp). Metade é cobrada ao abrir e metade ao fechar; trocar de moeda custa uma ida e volta inteira.
  - **maker:** 2 × (1,5 bps perp + 4 bps spot) = **11 bps**, taxas maker do nível base da Hyperliquid;
  - **taker:** 2 × (4,5 + 7) = 23 bps de taxas + 15 bps de *slippage* = **38 bps**.
  - Toda posição aberta é fechada no fim da janela, pagando o custo de saída.

## Variantes (fixadas antes dos dados, sem calibrar limiares)
- **F0 (sempre ligado):** abre no início da janela e fecha no fim.
- **F1 (liga e desliga por média passada), decidido a cada hora só com dados já fechados:**
  - entra quando a média anualizada das últimas 72 h passar de **+10% a.a.**;
  - sai quando a média das últimas 24 h ficar em **≤ 0% a.a.**
  - **Emenda antes da rodada (2026-12-22):** um teste sintético mostrou que, logo depois da saída, a média de 72 h ainda costuma estar acima de 10% e o F1 reentrava na hora seguinte, girando à toa. A entrada passa a exigir também que a condição de saída não esteja ativa (média de 24 h > 0). A mudança foi feita antes de olhar qualquer resultado com dados reais.
- **F2 (rotação entre as 3 melhores), decidido uma vez por dia às 00:00 UTC, com 3 vagas de 1/3 do capital cada:**
  - **alvo:** as até 3 moedas com média de 72 h acima de +10% a.a., em ordem decrescente;
  - **moeda mantida que saiu do alvo:** fecha se a média de 72 h estiver em ≤ 0% a.a.; caso contrário, só é trocada por uma moeda do alvo ainda não mantida se a diferença esperada até a próxima decisão (diferença das taxas horárias × 24 h) cobrir uma ida e volta de custo; senão, fica;
  - **vagas vazias** recebem as moedas do alvo que ainda faltam.

## Universos
- **Por moeda:** F0 e F1.
- **Core 4** (BTC, ETH, HYPE, SOL, onde há mais liquidez de spot) e **todas as 10** (teto teórico):
  - F0 e F1: capital dividido igualmente entre as moedas do universo; a parte desligada fica em caixa rendendo 0;
  - F2: rotação dentro do universo.

## Critério pré-registrado
Avaliado no custo **maker**, em cada combinação de variante, universo e eficiência (0,50× ou 0,67×).
- **PASSAR** (justifica investigar a liquidez real do spot e o risco de *basis*): alguma variante **no Core 4** com:
  - retorno líquido anualizado sobre o capital total de **≥ 12% a.a.**;
  - resultado **positivo nas duas metades**;
  - nenhuma moeda respondendo por **mais de 50%** do ganho.
- **PARAR:** nenhuma combinação passa de **8% a.a.** líquido sobre o capital total, ou todas as que passam de 8% falham em pelo menos uma metade.
- **INCONCLUSIVO:** qualquer outro caso, por exemplo:
  - melhor resultado entre 8% e 12% a.a.;
  - só passa nas 10 moedas e falha no Core 4.

O cenário taker é reportado, mas não entra no critério.

## Limites declarados
- **Só o preço do perp está em disco.** Não se simulam o *spread* nem o *basis* entre spot e perp na entrada e na saída, nem a profundidade real do spot. Isso só seria medido se esta etapa passar.
- **Margem e liquidação:** a perna perp pode sofrer chamada de margem ou liquidação num movimento forte de alta, sobretudo a 2×. O risco de liquidação não é simulado.
- **Período curto:** cerca de 208 dias, num período majoritariamente de queda. O *funding* depende do regime de mercado.
- **Viés das moedas:** são as 10 mais negociadas hoje, o que é viés de sobrevivência.

## Próximos passos (cada um exige autorização)
1. Rodar o script offline `tools/hyperliquid/funding_carry.py` e gerar o relatório com o veredito pelo critério acima.
2. Se passar: medir o *spread* e a profundidade do spot e o *basis* das moedas do Core 4, com coleta nova a ser autorizada.
