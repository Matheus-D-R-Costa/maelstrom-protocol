# v6 — índice amplo de traders (Hyperliquid, shadow)

**Status:** plano em draft, escrito a pedido do fundador em 2026-12-21. Em 2026-12-22 o fundador decidiu o universo ([D-010](../DECISIONS.md)), aposentou a v4 ([D-011](../DECISIONS.md)), fixou a regra de parada ([D-012](../DECISIONS.md)) e autorizou implementar o motor e testes localmente. A triagem na OCI terminou em 2026-12-22 com 71 aprovadas e a lista foi congelada com 33 + 33; o serviço `maelstrom-shadow-v6.service` roda na OCI desde 2026-12-22 16:29 UTC. D-010 por si só não a autoriza; subir serviço v6 exige autorização própria. Continua dentro de D-009: shadow em papel, sem capital nem ordens.

## Pergunta
Um índice amplo de traders copiáveis, sorteados sem ranking individual **após o filtro histórico de PnL de D-010**, com pesos por risco, trava de direção, alvo de volatilidade e livro consolidado, tem resultado líquido positivo e quedas menores que a v5b daqui para frente? O universo congelado reduz algumas fontes de viés futuro, mas mantém seleção anterior ao congelamento.

## Por que esta forma
Resultado das simulações de 2026-12-21 ([relatório do Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md), [séries](../wiki/series-promocao-rebaixamento-hyperliquid.md), [motor de pesos](../wiki/motor-pesos-hyperliquid.md)):
- Escolher pelo desempenho passado (consistência, ranking, reseleção, pesos multiplicativos) não mostrou vantagem.
- A diversificação com dezenas de contas explicou quase toda a estabilidade.
- Peso por risco reduziu quedas.
- Os aprovados na consistência compartilham uma inclinação vendida que pesou em ago/2026.

A v6 aposta na estrutura que reduz erros grandes, não em prever quem é melhor. **Nada nela cria edge:** se o conjunto de traders não tiver retorno líquido positivo, ela apenas perde menos.

## Universo
- **Congelado:** [universo de 2026-12-21](2026-12-21-hyperliquid-universe-frozen.json), com 4.827 contas do filtro de tamanho e atividade da v5b e SHA-256 `25bd83a3…`. A lista não muda durante o experimento.
- **Universo do sorteio ([D-010](../DECISIONS.md), 2026-12-22):** só as contas do universo congelado com PnL perp acumulado (`perpAllTime`, último ponto do cache `portfolio-perp.json.gz` do Gate v5b) ≥ US$ 50 mil: **1.084** das 4.827, sem nenhuma consulta nova.
  - Usa `perpAllTime`, o que a camada 1 testou, e **não** o `allTime` do leaderboard, que mistura spot, HYPE e outros ganhos e já contaminou a v4. Pelo `allTime` seriam 1.941 contas; cerca de 870 delas só passavam por ganhos fora de perps.
  - **Decisão do fundador sobre o INCONCLUSIVO:** a camada 1 deu PASSAR (+1,55 p.p. por mês, p = 0,014) e o teste "como era na data" deu INCONCLUSIVO (+3,7 p.p. em 3 meses, p = 0,060). O filtro fica mesmo assim, porque o grupo sem filtro ficou atrás e quebrou mais nos 3 cortes (17–19% × 12–14%), e sem filtro a premissa do índice amplo não se sustenta: o trader elegível típico tem mediana perto de zero ou negativa ([relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)).
- **Corte de saldo antes de congelar (decisão do fundador, 2026-12-22):** depois da triagem, o comando `freeze` consulta o saldo efetivo ao vivo só das aprovadas e exclui quem tiver menos de US$ 10 mil, o mesmo piso da v5b. Motivo: na triagem apareceram aprovadas com saldo perp perto de zero, cuja razão posição ÷ saldo explodiria a carteira-alvo.
- **Saldo efetivo = conta unificada (decisão do fundador, 2026-12-22):** `accountValue` perp (`clearinghouseState`) + stablecoins USD do spot (`spotClearinghouseState`), lista explícita USDC, USDT0, USDE e USDH, nunca tokens voláteis (HYPE, BTC, ETH spot). A soma é com sinal: saldo spot negativo (empréstimo) reduz o saldo efetivo. Motivo: o primeiro `freeze`, só com o saldo perp, deixou 35 de 71; 32 das 36 excluídas tinham ≥ US$ 10 mil em stablecoins no spot (dinheiro parado em spot ou colateral de conta unificada). Limite conhecido: se em alguma conta unificada parte do colateral aparecer nos dois saldos, o efetivo fica um pouco superestimado.
- **Divisão (decisão do fundador, 2026-12-22):** com as aprovadas que sobrarem, o índice e o controle recebem n = mín(50, aprovadas ÷ 2) cada, na ordem sorteada, para A e C terem o mesmo tamanho. O mínimo é 25 por grupo (25 × 5% = 125%, então o teto de 5% ainda fecha). Com menos de 50 aprovadas, nada é congelado e o fundador decide.

## Escolha dos traders (sem ranking após o pré-filtro de PnL)
- **Filtros de copiabilidade da v5b**, sem ranking de consistência adicional; o pré-filtro de PnL de D-010 permanece obrigatório:
  - 5 ou mais ciclos fechados em 30 dias;
  - tempo mediano de posição entre 60 minutos e 14 dias;
  - no máximo 100 fills por dia;
  - sobreposição comprado e vendido de no máximo 10%;
  - sem martingale;
  - posições abertas dentro do limite.
- **Ordem de triagem:** embaralhamento com semente `20261221` dos 1.084 endereços em ordem crescente; a triagem avalia nessa ordem e para quando **100** contas passarem ou o universo acabar.
- **Índice principal e controle:** as primeiras `n` e as próximas `n` aprovadas, disjuntas, conforme a regra `n = mín(50, aprovadas ÷ 2)` e mínimo de 25 por grupo acima.
- **Execução da triagem (decisão do fundador, 2026-12-22):** na OCI, em `~/maelstrom-v6`, separada da v5b; teto de 500 de peso por minuto (700 a partir de 2026-12-22 ~11:00 de Brasília, por decisão do fundador); checkpoint a cada 25 contas com retomada na mesma janela de 30 dias; para no primeiro erro ou HTTP 429, sem gravar a conta que falhou. Pior caso: as 1.084 contas, ~3,3 horas.

## Motor (fixado antes de rodar)
- **Capital em papel:** US$ 10.000.
- **Pesos:** proporcionais a 1/desvio dos retornos mensais perp dos últimos 12 meses válidos (piso 0,005), com **teto de 5%** por trader. Contas sem 12 meses recebem o peso mediano.
- **Travas por trader (decisão do fundador, 2026-12-22):**
  - saldo efetivo ao vivo (perp + stablecoins do spot, como no corte) abaixo de US$ 10 mil conta como exposição zero, para quem sacar durante os 30 dias;
  - alavancagem bruta lida de um trader (soma de |posição| ÷ saldo efetivo) acima de 3 é reescalada proporcionalmente para 3, para nenhum trader isolado sequestrar o índice.
- **Carteira-alvo por ativo:** soma, por trader, de peso × (posição nocional do trader ÷ saldo efetivo do trader) × capital × exposição.
- **Trava de direção:** a exposição líquida, comprada menos vendida, não passa de **50% do capital**. O excesso é cortado proporcionalmente no lado dominante.
- **Teto por ativo:** 20% do capital em nocional bruto.
- **Alvo de volatilidade:** exposição = mín(1, 2,1% ÷ volatilidade diária realizada do índice nos últimos 14 dias). O alvo de 2,1% ao dia equivale a ~40% ao ano. Nos primeiros 14 dias, a exposição é de 50%.
- **Rebalanceamento:** a cada 5 minutos, só quando a diferença para o alvo num ativo passar de 10% do alvo e de US$ 50.
- **Custos:** os mesmos cenários base e pessimista de taxas e slippage da v5b, mais funding.
- **Parâmetros escolhidos sem calibração**, de propósito, para não ajustar ao passado.

## Livros comparados
- **v6-A:** motor completo sobre o índice principal.
- **v6-B:** mesmos 50 traders com pesos iguais, com livro consolidado, sem trava de direção e sem alvo de volatilidade. Isola o efeito das travas.
- **v6-C:** motor completo sobre o índice-controle. Mostra o quanto o resultado depende de quais 50 foram sorteados.
- **v5b Principal e Controle:** os livros atuais, só como referência. A estrutura é diferente (cópia de trades com margem fixa), então a comparação é por retorno sobre o capital e maior queda.

## Dados e orçamento de IP
- **Estado:** `clearinghouseState` dos 100 traders (índice e controle) a cada 60 s, peso 2 cada, ~200 de peso por minuto. `spotClearinghouseState` (peso 2) no ritmo do rebalanceamento, a cada 5 minutos, ~40 de peso por minuto em média; o saldo spot fica em cache entre as leituras e, em erro, vale o último conhecido. Preços por `allMids` a cada minuto, peso 2. Não precisa de fills, porque o motor segue posições, não trades.
- **Orçamento na OCI:** a v4 foi aposentada em 2026-12-22 ([D-011](../DECISIONS.md)); v5b ~100–220 + v6 ~250 de peso por minuto (teto do cliente da v6: 420, ~300 efetivos) cabem com folga no teto de 1.200. Subir a v6 exige autorização própria.
- **Funding:** `metaAndAssetCtxs` uma vez por hora (peso 20); cada livro paga ou recebe a taxa horária sobre o nocional aberto.

## Avaliação
- **Datas:** leitura intermediária aos 14 dias, só descritiva; avaliação aos 30 dias.
- **Favorável, não prova:** v6-A com líquido positivo nos cenários base e pessimista, maior queda menor que a da v6-B, e v6-C com o mesmo sinal da v6-A.
- **Desfavorável:** v6-A com líquido ≤ 0 no cenário base.
- **Inconclusivo:** qualquer outro caso.
- **Teste histórico em paralelo com universo congelado:** em março de 2027, aplicar a regra ao universo congelado nos meses de dez/2026 a fev/2027 (~4.800 consultas `portfolio`, grátis, com autorização própria). Quem quebrar nesse período continua contado; permanecem possíveis vieses de seleção e cobertura anteriores ao congelamento.

## Regra de parada ([D-012](../DECISIONS.md))
A v6, junto com a observação da v5b, é o último teste estrutural limpo de copy trading direcional na Hyperliquid dentro de D-009. Se as duas falharem em entregar retorno líquido positivo nos 30 dias, não se cria v7 nem camadas extras.

**D-013:** se uma delas for inconclusiva por poucos sinais ou dados incompletos, o encaminhamento será decidido na ocasião; isso não é automaticamente falha nem autorização para extensão, v7 ou novas camadas.

## Implementação
Motor em `tools/hyperliquid/v6_index.py`, testes em `tools/hyperliquid/test_v6_index.py`. Escolhas de implementação onde o plano não fixava detalhe:
- **Capital** de cada livro é o patrimônio marcado a mercado (US$ 10.000 iniciais mais resultado).
- **Ordem das travas:** teto por ativo, depois trava de direção, depois alvo de volatilidade. Como as três escalam para baixo, nenhuma desfaz a anterior.
- **Volatilidade do índice:** desvio dos retornos diários UTC da carteira-alvo sem o alvo de volatilidade, marcada pelo `allMids`.
- **v6-B** mantém o teto por ativo e a regra de rebalanceamento; tira só a trava de direção e o alvo de volatilidade (exposição sempre 1).
- **Custos:** taxa taker de 4,5 bps mais *slippage* de 15 bps (base) ou 50 bps (pessimista) sobre cada nocional negociado, os mesmos de `tools/hyperliquid/gate2_backtest.py`. Cada livro roda nos dois cenários (6 livros).
- **Trader sem estado** numa rodada mantém a última posição conhecida; saldo ≤ 0 não contribui.

## Fora deste plano
- **[Sinal contrário das contas voláteis](../wiki/sinal-contrario-volateis-hyperliquid.md):** não é filtro nem trava da v6. Seria uma segunda mudança ao mesmo tempo e impediria saber o que funcionou. Pode virar desafiante depois de testada.
- **Ranking adicional por desempenho, reseleção e rebaixamento:** as variantes testadas ficaram sem evidência de vantagem; o pré-filtro de PnL de D-010 continua aplicável.

## Riscos
- O índice amplo pode só refletir a média dos traders, que pode ser negativa depois de custos.
- Copiar proporcionalmente ao saldo do trader depende de `accountValue` correto. Contas com saldo em spot ou subcontas distorcem a proporção.
- 30 dias é um regime de mercado só.
- Os parâmetros do motor não foram testados e podem ser ruins; mudá-los no meio invalida o experimento.

## Próximos passos (cada um exige autorização)
1. ~~Universo do sorteio~~ — decidido em D-010.
2. ~~Motor e testes locais~~ — feito em 2026-12-22.
3. Triagem na OCI — concluída em 2026-12-22 (16:09 UTC): 1.084 avaliadas, 71 aprovadas, todas as chamadas HTTP 200. O `freeze` deixou 35 com saldo perp ≥ US$ 10 mil (< 50), então **nada foi congelado**. Diagnóstico: 32 das 36 excluídas têm ≥ US$ 10 mil em stablecoins no saldo spot (contas unificadas ou dinheiro parado em spot), e o corte e o motor usam só o saldo perp. O fundador escolheu medir o saldo efetivo (perp + stablecoins do spot) no corte e no motor; o segundo `freeze` (16:26 UTC, 142 consultas sem erro) manteve 67 e congelou **33 no índice e 33 no controle** na [watchlist da v6](2026-12-22-hyperliquid-v6-watchlist.json) (SHA-256 `8d0f502e…`). Excluídas 4: três com saldo ≈ 0 e uma com stablecoins negativas (−US$ 481 mil).
4. ~~Aposentar a v4~~ — feito em 2026-12-22 (D-011).
5. ~~Subir a v6 na OCI como serviço separado~~ — autorizado e feito em 2026-12-22: `maelstrom-shadow-v6.service` habilitado, rodando de `~/maelstrom-v6` desde 16:29 UTC com a lista `8d0f502e…`; primeiro rebalanceamento e `mark` às 16:31 UTC sem erros. Leitura final após 30 dias (D-012).
