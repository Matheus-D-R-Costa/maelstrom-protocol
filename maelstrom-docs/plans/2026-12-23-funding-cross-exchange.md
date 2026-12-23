# Arbitragem de *funding* entre exchanges, Hyperliquid × Binance, 2023–2026 (Porta A)

**Status:** **executado em 2026-12-23: INCONCLUSIVO; frente encerrada pelo fundador ([D-022](../DECISIONS.md)), sem Etapa B.** X1 maker 1,0× deu +17,0% a.a., com 2025 e 2026 perto de zero; os taker ficaram abaixo de 9% a.a. Veja o [relatório](../raw/processed/2026-12-23-funding-cross-exchange-report.md). Plano pré-registrado em 2026-12-23 **antes** de baixar qualquer dado da 2ª exchange e antes de qualquer simulação. Frente nova *kill-fast* autorizada pelo fundador ([D-021](../DECISIONS.md)). Não altera D-012, D-016 (carry de *funding* na própria Hyperliquid), D-018 nem D-020. v5b e v6 não são tocadas. Papel, R$ 0, sem capital nem ordens (D-009).

## Pergunta
Ficar vendido no perp da exchange que paga mais *funding* e comprado no perp da outra, na mesma moeda, rende de forma estável de 2023 a 2026 depois das taxas de giro? Esta Etapa A mede só o *spread* de *funding* menos as taxas.

## Dados
- **Hyperliquid: zero consultas novas.** Velas e *funding* já em disco, dos testes de [momentum fora da amostra](2026-12-22-hyperliquid-momentum-oos.md) e do [fator tamanho](2026-12-23-hyperliquid-fator-tamanho.md), conferidos pelos dois `manifest.json`.
  - Esse cache cobre o Top 20 e a faixa 31–70 só nos dias em que o teste correspondente precisou deles. Medido antes deste plano, ele cobre, nos 4 dias em torno de cada dia, cerca de **74% dos dias-moeda do Top 30** em 2024–2026 e **50% em 2023**.
  - Nada é baixado para completar. Dia sem *funding* da Hyperliquid em disco é dia sem dado.
- **2ª exchange: Binance USDⓈ-M Futures**, GET `https://fapi.binance.com/fapi/v1/fundingRate` (*funding*) e `/fapi/v1/klines` 1d (conferência de identidade). Se o piloto mostrar bloqueio de IP ou região (HTTP 403 ou 451), troca-se para a Bybit (`api.bybit.com/v5/market/funding/history`) com as mesmas regras, sem simular nada antes.
- **Coleta desta máquina local**, com IPv4 distinto da OCI:
  - só endpoints públicos gratuitos, sequencial, ≥ 1 s entre consultas (≤ 300 por 5 minutos, abaixo do limite de 500 por 5 minutos do `fundingRate`);
  - parada no primeiro erro ou HTTP 429/418;
  - período de 2023-05-01 a 2026-12-21.
- **Brutos fora do git** (`candles/` e `funding/` na pasta `raw/processed/2026-12-23-funding-cross-exchange/`), com `manifest.json` (contagem e SHA-256) e `requests.json` versionados.

## Piloto (1 moeda, BTC)
Antes da coleta completa, só BTCUSDT. Confirmar:
- HTTP 200;
- formato das linhas (`fundingTime`, `fundingRate`);
- intervalo real das taxas (8 h, 4 h ou 1 h);
- que a soma por dia UTC bate com a convenção do cache da Hyperliquid.

O piloto é registrado no relatório.

## Mapeamento e identidade
- **Universo:** moedas que passaram pelo **Top 30 point-in-time** da Hyperliquid de 2023 a 2026, por volume em dólar dos 30 dias, o mesmo ranking dos testes anteriores. Medido antes deste plano: **154 moedas, 25 hoje delistadas**.
- **Símbolo na Binance, por regra fixa:**
  - moeda com prefixo `k` seguido de maiúscula vira `1000` + resto + `USDT` (ex.: kPEPE → 1000PEPEUSDT);
  - as demais viram moeda + `USDT`;
  - sem tabela de apelidos: renomeações (ex.: RNDR/RENDER, MATIC/POL) ficam como a regra der.
- **Conferência de identidade** (mesmo ticker pode ser outro projeto): a moeda só entra se, nos dias com fechamento nas duas exchanges, a **mediana de |fechamento HL / fechamento Binance − 1| for ≤ 2%**, com pelo menos 30 dias em comum.
  - Sem velas na Binance, sem 30 dias em comum ou acima de 2%: fica fora e é listada.
  - O *funding* só é baixado para as moedas que passam.

## Convenção diária
- *Funding* somado por **dia UTC**: a taxa que vence em t pertence ao dia de t − 1 ms, como no cache da Hyperliquid.
  - Hyperliquid: taxas horárias (até 2023-06-07, uma de 8 h a cada 8 h).
  - Binance: taxas no intervalo do símbolo.
  - Linhas repetidas contam uma vez.
- **Dia com dado** nos dois lados: Hyperliquid com o dia coberto em disco e ao menos uma taxa; Binance com ao menos uma taxa.
- **Spread do dia:** s(d) = *funding* Binance(d) − *funding* Hyperliquid(d). Positivo: vender na Binance e comprar na Hyperliquid recebe s(d). Negativo: o inverso.

## Regras (fixas, sem calibrar)
- **Decisão 1× por dia às 00:00 UTC do dia i**, só com dados até o fim do dia i − 1. A posição decidida recebe o *spread* do dia i.
- **Entrada:** moeda no Top 30 do ranking até o dia i − 1, com dado nos dois lados nos dias i − 3, i − 2 e i − 1.
  - **Spread de 72 h:** média de s nesses 3 dias × 365.
  - **Direção:** vende onde o *funding* é maior.
- **X1 (base):**
  - entra se |*spread* 72 h| ≥ **25% a.a.**;
  - até **5 moedas** ao mesmo tempo; vagas livres vão para os maiores |*spread* 72 h|;
  - posições abertas não são trocadas por candidatas melhores;
  - sai quando o *spread* das últimas 24 h (dia i − 1) na direção da posição × 365 fica **< 5% a.a.** (inclui inversão de sinal).
- **X2 (seletiva):** igual à X1, com entrada em **≥ 40% a.a.** e saída abaixo de **10% a.a.**
- **Pesos:** iguais entre as ativas, no máximo 20% do nocional por moeda. Com até 5 moedas, cada uma fica com **20%**; vaga vazia fica em caixa.
- **Sem dado:** a moeda continua na carteira mesmo saindo do Top 30.
  - Se faltar dado em qualquer lado no dia i − 1, a posição é fechada na decisão do dia i (saída forçada, com custo, contada).
  - Se faltar dado no dia i com a posição aberta, o *spread* desse dia conta zero e o dia é contado.
- **Ordem na decisão:** primeiro as saídas, depois as entradas.
- **Fim do período:** as posições abertas são fechadas com custo.

## Capital e custos
- **Eficiência de capital (retorno sobre o capital total C):**
  - **0,67×**: nocional de 0,67 C por perna, margem de 0,5 C por perna, ~1,33× de alavancagem com colchão;
  - **1,0×**: nocional de 1,0 C por perna, 2× por perna.
  - Retorno do dia = eficiência × Σ 0,2 × direção × s(i) − custos do dia.
- **Custos das 4 pernas** (abrir e fechar nas duas exchanges), sobre o nocional de uma perna:
  - **maker 12 bps** e **taker 40 bps** de ida e volta completa;
  - metade cobrada na entrada e metade na saída.

## Medidas
Para X1 e X2, nos dois custos e nas duas eficiências:
- CAGR, retorno total, Sharpe (√365) e maior queda;
- retorno por ano (2023 parcial, de meados de maio) e CAGR das duas metades;
- moeda com maior fatia do ganho líquido;
- número de entradas, duração média, saídas forçadas por falta de dado;
- dias sem posição e média de posições abertas;
- divisão por direção (vendido na Binance ou na Hyperliquid).

Também: cobertura (dias-moeda do Top 30 com dado nos dois lados, por ano), moedas sem símbolo ou reprovadas na identidade, e o piloto.

## Critério pré-registrado
- **Uma combinação (X1 ou X2, num custo) passa** quando, ao mesmo tempo:
  - CAGR em 1,0× ≥ **15% a.a. no taker (40 bps)** ou ≥ **20% a.a. no maker (12 bps)**;
  - CAGR positivo em 0,67× no mesmo custo;
  - CAGR positivo nas duas metades;
  - ≥ **3 de 4 anos** positivos;
  - nenhuma moeda acima de **40%** do ganho líquido.
- **PASSAR** (justifica uma Etapa B, com *basis* de preço e liquidação, com autorização própria): alguma combinação passa.
- **PARAR:** nenhuma variante passa de **10% a.a.** no maker em 1,0× nem de **8% a.a.** no taker em 1,0×. Também PARAR se toda combinação acima desses pisos falhar na consistência (metades positivas e ≥ 3 de 4 anos).
- **INCONCLUSIVO:** os demais casos.

Leitura do critério do fundador: "falha na consistência temporal" foi lido como valendo para cada combinação que supera os pisos de PARAR, no mesmo custo, em 1,0×.

## Limites esperados (registrados antes)
- **Só *spread* de *funding* menos taxas.** Fica fora desta Etapa A:
  - *basis* de preço entre as exchanges na entrada e na saída;
  - risco de liquidação intradiária de uma perna;
  - custo de transferir margem entre exchanges;
  - limites de posição.
  
  Esses pontos só entram numa Etapa B se esta passar.
- O universo fica limitado aos dias em que o cache da Hyperliquid tem *funding* (sobretudo Top 20 e faixa 31–70). As posições 21–30 ficam menos cobertas.
- Ranking por volume só da Hyperliquid. Média diária, sem caminho intradiário do *funding*.

## Próximos passos
1. Commitar este plano, depois o script e os testes.
2. Piloto BTC; depois, velas e *funding* da Binance para o universo.
3. Rodar a análise, escrever o relatório, atualizar wiki e log, rodar testes e `wiki-lint --strict` e commitar no main.
