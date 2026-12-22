# Tendência e momentum sistemáticos nos 10 perps: teste kill-fast offline (Hyperliquid)

**Status:** executado em 2026-12-22; **veredito PASSAR pela M2**, com ressalvas de amostra curta e concentração no tempo ([relatório](../raw/processed/2026-12-22-hyperliquid-momentum-report.md)); o próximo passo exige autorização. Plano pedido pelo fundador em 2026-12-22 como **último** teste kill-fast offline, com regras fixadas **antes** da análise. Usa **somente** os `data-*.json` já salvos em [2026-12-22-hyperliquid-bloco2-stage-a/](../raw/processed/2026-12-22-hyperliquid-bloco2-stage-a/): **zero consultas à API**, sem tocar na OCI (v5b e v6 intactas). Dentro de D-009: papel, R$ 0.

## Pergunta
Seguir tendência, o oposto da reversão testada no Bloco 2, rende de forma líquida nos 10 perps com rebalanceamento lento e alvo de volatilidade?

## Dados
- **Base:** velas de 1 h e *funding* horário real das 10 moedas (BTC, ETH, HYPE, ZEC, SOL, ONDO, NEAR, INIT, XRP, WLD), ~208 dias até 2026-12-22.
- **Preço diário:** fechamento da vela das 23:00 UTC, que é o preço às 00:00 UTC. Só entram dias UTC completos.

## Regras comuns
- **Rebalanceamento:** 1× por dia às 00:00 UTC, usando só fechamentos até aquele instante.
- **Faixa de tolerância, igual à da v6:** uma moeda só é negociada quando a diferença para o alvo passa de 10% do alvo, quando o sinal inverte ou quando o alvo vai a zero.
- **Carteira:** pesos sobre o patrimônio. Entre rebalanceamentos, os pesos derivam com o preço.
- **Alvo de volatilidade, igual à v6:**
  - a carteira-base tem exposição bruta 1 (soma de |peso| = 1);
  - exposição = mín(1, 2,1% ÷ desvio dos últimos 14 retornos diários da carteira-base), calculado só com o passado;
  - nos primeiros 14 dias, a exposição fica em 0,5;
  - teto de exposição bruta de 100%.
- **Custos (os mesmos do Bloco 2 e da v6):**
  - base: 19,5 bps por lado (39 ida e volta);
  - pessimista: 54,5 bps por lado (109 ida e volta);
  - aplicados sobre o nocional negociado.
- ***Funding*:** o real, hora a hora. Comprado paga taxa positiva, vendido recebe. Calculado sobre o peso do início do dia.
- **Aquecimento:** 14 dias de preço para os sinais e a volatilidade. A avaliação começa no primeiro dia com sinal e é a mesma janela para todas as estratégias.

## Variantes (fixadas antes, sem calibrar)
- **M1, tendência por moeda (*time-series*):**
  - peso ∝ sinal do retorno de 14 dias (+1 ou −1) ÷ volatilidade diária de 14 dias da moeda;
  - normalizado para exposição bruta 1;
  - a direção só muda quando o sinal vira.
- **M2, força relativa (*cross-sectional*):**
  - a cada 3 dias, compra as 3 moedas de maior retorno em 14 dias e vende as 3 de pior retorno, com 1/6 cada;
  - fica neutra em dólar (50% comprado, 50% vendido);
  - nos dias entre as trocas, mantém a composição e só ajusta a exposição pela faixa de 10%.
- **Referências:** comprar e segurar BTC, e uma cesta equiponderada das 10 moedas comprada no início sem rebalancear. Ambas são posições em perp, pagando o *funding* real e o custo de entrada e saída, sem alvo de volatilidade.

## Medidas
- **Retorno anualizado:** CAGR líquido = (patrimônio final ÷ inicial)^(365 ÷ dias) − 1.
- **Sharpe anualizado:** média ÷ desvio dos retornos diários líquidos × √365.
- **Maior queda:** pior recuo do patrimônio em relação ao pico anterior.
- **Metades:** CAGR de cada metade da janela, divididas pelo ponto médio do calendário.
- **Concentração:** fatia do ganho total explicada pela moeda que mais contribuiu (resultado, *funding* e custo atribuídos a cada moeda).

## Critério pré-registrado (custo base)
- **PASSAR** (justifica testar fora da amostra, numa janela maior ou em shadow): M1 ou M2 com, ao mesmo tempo:
  - CAGR líquido **≥ 15% a.a.**;
  - Sharpe **≥ 0,8**;
  - CAGR positivo nas **duas metades**;
  - nenhuma moeda respondendo por **mais de 50%** do ganho.
- **PARAR:** M1 e M2 falham as duas, cada uma por pelo menos um destes motivos:
  - CAGR **≤ 0** ou **< 8% a.a.**;
  - CAGR negativo (≤ 0) em **uma das metades**.
- **INCONCLUSIVO:** os demais casos.

O cenário pessimista e as referências são reportados, mas não decidem o veredito.

## Limites declarados
- **Janela e moedas:** ~7 meses, majoritariamente de queda, e as 10 moedas mais negociadas hoje (viés de sobrevivência).
- **Execução:** preço de fechamento diário, sem simular o caminho dentro do dia nem *stops*.
- **Poder estatístico:** baixo. Uma janela curta pode favorecer ou punir tendência só pelo regime.
