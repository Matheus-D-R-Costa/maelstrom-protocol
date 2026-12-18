# Triagem kill-fast — Hyperliquid (Gate 1)

**Status:** investigação exploratória separada em draft, autorizada em 2026-12-18. **Não reabre D-007 nem altera o encerramento do ramo PumpSwap/Solana (D-009).** Zero capital, zero chave privada, zero API paga, zero bot de execução e zero campanha contínua. Este documento não promete rentabilidade.

**Gate 2 v2:** a v1 do Gate 2 tinha bug de ordenação; a reexecução corrigida também terminou **PARAR** ([relatório v2](../raw/processed/2026-12-18-hyperliquid-gate2-report-v2.md)).

**Correção e Gate 2:** o veredito do Gate 1 foi corrigido para **PASSAR** (critério de histórico = consulta completa, não atividade em 29 dias) e o Gate 2 foi executado em 2026-12-18 com **PARAR**: ver [relatório Gate 2](../raw/processed/2026-12-18-hyperliquid-gate2-report.md). Nenhum capital liberado; próximo passo possível (não autorizado) seria forward shadow gratuito.

**Execução v2 (veredito original, superado):** o Gate 1 foi executado em 2026-12-18 com 50 contas estratificadas/aleatórias e terminou **PARAR**: 83 requisições totais (80 iniciais + 3 de candles 5m), sem 429; 47 consultas completas de 30 dias, 41 com fills perp, mas apenas **8 contas com atividade observada em ≥29 dias** e **7 passaram aos filtros**. 5m não cobre 30 dias na fonte pública; 15m e funding cobrem. Gate 2 não foi executado. Ver [relatório v2](../raw/processed/2026-12-18-hyperliquid-gate1-report-v2.md); o [relatório v1](../raw/processed/2026-12-18-hyperliquid-gate1-report.md) permanece histórico.

## Decisão de processo

Só há uma etapa executável agora: **Gate 1**. O Gate 2 fica apenas desenhado; não será executado antes de PASSAR o Gate 1. Um gate classificado como PARAR ou INCONCLUSIVO interrompe o avanço. Limites numéricos são critérios operacionais desta triagem, não ótimos empíricos.

## Orçamento da sonda Gate 1

- Máximo **40 chamadas/requisições públicas** no total (incluindo arquivos públicos de população); uma por vez, pausa ≥1 s; máximo **20 min ativos**; sem retries; sem chave; sem pagar; ao primeiro 429/bloqueio, parar a rota e registrar.
- Respeitar o limite documentado de **1200 de peso por minuto por IP**. `userFills`/`userFillsByTime` têm peso 20 + peso adicional por itens retornados; `l2Book`, `allMids` e `clearinghouseState` peso 2; outras consultas info peso 20; `candleSnapshot` tem peso adicional por candles. Não disparar consultas em paralelo.
- Consultar somente leitura: `POST https://api.hyperliquid.xyz/info` e, para população, o arquivo público `stats-data.hyperliquid.xyz/Mainnet/leaderboard` (não documentado; registrar a limitação). WebSocket público pode ser testado por uma conexão curta e registrada, mas não é necessário para aprovar histórico.
- Salvar cada chamada com horário UTC, método/tipo, parâmetros, status, contagem/tamanho, erro e latência; não salvar chave nem material sensível.

## Fontes oficiais consultadas

- [Info endpoint](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint.md): `userFills` retorna até 2000 fills recentes; `userFillsByTime` retorna até 2000 por resposta e somente os 10.000 fills mais recentes; `candleSnapshot` mantém as 5000 candles mais recentes; `l2Book` retorna até 20 níveis por lado.
- [Rate limits](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/rate-limits-and-user-limits.md): limite agregado por IP de 1200/minuto.
- [WebSocket subscriptions](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/websocket/subscriptions.md): há assinaturas públicas de mercado e dados de usuário; não presumir disponibilidade de histórico por WebSocket.

## Por que Hyperliquid — hipótese, não fato

Hipótese a verificar: API pública gratuita, ausência de gas de execução on-chain, CLOB líquido, taxa taker baixa (~4,5 bps/lado), ativos perpétuos sem rug de pool/contrato e ordem mínima de US$ 10 poderiam acomodar uma banca pequena (~US$ 100 / R$ 500) com OPEX R$ 0. Nenhum desses números deve ser tratado como medido para o seguidor antes da sonda; taxa, spread, funding, liquidação e risco de execução precisam entrar no Gate 2.

## Gate 1 — fonte gratuita e população copiável

### Verificações mínimas

1. **Histórico:** testar `userFills` e `userFillsByTime` em amostras. Registrar limite observado por resposta, quantidade de fills, menor/maior timestamp, cobertura em dias e paginação necessária para recuperar ≥14 dias (preferência 30 dias). Se 2000 fills limitarem a janela, não chamar a amostra de 30 dias.
2. **Estado de mercado/usuário:** verificar resposta real de `clearinghouseState`, `candleSnapshot` 1m e 5m, `l2Book` e `fundingHistory` (BTC/ETH ou ativo escolhido), sem confundir existência de endpoint com histórico completo.
3. **População:** obter endereços públicos de leaderboard/vaults se disponíveis e registrar o tamanho. O leaderboard tende a mostrar vencedores atuais: há **viés de sobrevivência/seleção** e endereços podem incluir vaults, spot e subcontas. Se não houver população histórica point-in-time gratuita, o teste futuro exigirá **forward shadow gratuito** (congelar watchlist hoje e observar 14–30 dias sem dinheiro), em vez de fingir backtest sem sobrevivência.
4. **Perfil de copiabilidade:** antes de escolher traders, aplicar critérios explícitos:
   - **HFT/market maker:** excluir se excesso de fills/dia ou hold médio curto tornar a taxa taker incompatível. Limiar operacional inicial: >200 fills/dia ou mediana de hold <30 min; reportar incerteza e não classificar como taxa ótima.
   - **Martingale/preço médio infinito:** excluir adições repetidas em prejuízo com drawdown extremo/risco de liquidação. Usar evolução de posição/`startPosition`, PnL e exposição; sem histórico suficiente, desconhecido.
   - **Hedger cross-exchange/funding-only:** excluir quando a posição não tiver direção econômica coerente ou a evidência indicar hedge/funding isolado; não acusar sem dados.
   - **Incompatível com banca pequena:** excluir frequência/tamanho que exijam mais que US$ 10–25 por ordem, alavancagem >1–2x ou risco de liquidação; **nunca copiar a alavancagem bruta do alvo**. Ordem mínima pública de US$ 10 é hipótese a confirmar; impacto/spread no tamanho pequeno deve ser medido.
   - Nunca filtrar por “lucro recente” sem registrar que isso é descoberta, não validação.

### Critérios de decisão do Gate 1

| Resultado | Condição objetiva |
|---|---|
| **PASSAR** | Recuperar gratuitamente histórico limpo de **≥30 dias** (ou ≥14 dias de seleção + ≥14 dias futuros) para **≥30 traders**, com preços/funding compatíveis; e **≥10 traders** passarem aos filtros estruturais de copiabilidade. Registrar chamadas, cobertura, limites, erros e ausência de custo pago. |
| **PARAR** | A rota gratuita disponível, dentro do orçamento, falha comprovadamente em fornecer o histórico/campos mínimos; ou a população filtrada tem **0 traders copiáveis**; ou a única forma de obter dados/copiar exige infraestrutura paga incompatível com a banca de referência. Registrar o escopo e não contratar. |
| **INCONCLUSIVO** | Orçamento/rate-limit/paginação impede testar ≥30 traders, faltam preços/funding/estado, só há <30 traders com histórico recuperável, <10 passam, ou viés de leaderboard impede separar seleção de avaliação sem forward shadow. Parar antes do Gate 2; não converter falta de dados em lucro ou segurança. |

**Relatório obrigatório:** lista de chamadas, cobertura observada, url/tipo de cada endpoint, população obtida, viés reconhecido, filtros aplicados, resultado e limitações. Se Gate 1 não passar, **não executar Gate 2, não pedir capital e não alterar D-007**.

## Gate 2 — desenho apenas (não executar antes de PASSAR Gate 1)

- **Separação temporal:** congelar regras e watchlist usando apenas a primeira metade histórica (ex.: dias 1–15 ou 1–30); simular o seguidor exclusivamente na segunda metade futura (dias 16–30/31–60). Sem vazamento de fills, PnL ou seleção futura. Com viés de leaderboard sem histórico point-in-time, exigir forward shadow gratuito de 14–30 dias com watchlist congelada hoje.
- **Atraso:** cenários obrigatórios de **+3 s, +5 s e +10 s** na entrada e saída, usando o primeiro preço/estado observável após o atraso; sem tick, usar o pior preço do candle seguinte e registrar a aproximação. `slot+1`/execução instantânea não é base.
- **Custos:** taxa taker documentada (~4,5 bps/lado; 9 bps round-trip quando confirmada para a conta) + **spread/slippage conservador de 5–15 bps por lado ou equivalente documentado** + **funding real pago/recebido** e falhas; se os valores variarem por ativo, usar dados do período e cenário conservador. Não usar custo zero como base.
- **Banca e risco:** banca de referência **US$ 100**, posição fixa de **US$ 15–25**, alavancagem máxima **1x–2x** (nunca copiar a do alvo), stop próprio, preço de liquidação, margem, funding e caixa de reserva. Verificar se a posição mínima e o risco de liquidação são compatíveis; não aumentar tamanho para “salvar” a estratégia.
- **Controles obrigatórios:** (a) buy-and-hold BTC/ETH no mesmo período e custo; (b) traders aleatórios da mesma população filtrada, com mesmas regras/custos; (c) avaliar saída espelhada proporcional quando o inventário do alvo permitir versus tempo fixo congelado (ex.: 60 min) e reportar quais dados faltaram. Não escolher a melhor saída após ver o resultado.
- **Critério de PASSAR no Gate 2:** portfólio do seguidor líquido de custos, funding e falhas **positivo** com banca de US$ 100 e OPEX zero nos cenários de atraso, e vantagem líquida sobre os controles no cenário base. Se só passar em custo zero/execução instantânea, classificar **incopiável**; se infraestrutura paga for necessária, registrar **inviável para o capital atual**. Sem lucro líquido positivo fora da amostra, parar.
- **Registro:** pré-registrar datas UTC, universo, filtros, tamanho, atrasos, custos, funding, saída, regra de liquidação e hash dos dados/código antes de observar o período futuro. Nenhum resultado autoriza capital; eventual reabertura formal de D-007 exige pedido explícito separado do fundador.
