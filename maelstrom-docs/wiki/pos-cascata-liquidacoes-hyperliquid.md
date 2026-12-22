---
titulo: "Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: [D-015]
supersede: []
---

# Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid

Hipótese: em vez de inverter individualmente cada operação de um trader perdedor (o que também perde em taxas e tendências), explorar dois mecanismos públicos da Hyperliquid — excesso extremo de manada alavancada e distorções de preço imediatamente após cascatas de liquidação forçada.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-22. Não testada, não é estratégia aprovada e não autoriza coleta, bot ou capital.** Continua dentro de D-009 (pesquisa gratuita em papel) e não altera a v5b nem a v6.

## Por que o "anti-copy ingênuo" falha
Inverter 1 para 1 a ordem de um perdedor ("o perdedor entrou *short* em BTC, então o algoritmo entra *long*") **não gera lucro automático**:
- Inverter uma operação exige pagar custos próprios; se a perda do alvo decorrer principalmente de taxas, *slippage* ou gestão de risco, a inversão não garante vantagem. Não foi medida uma taxa de acerto típica neste estudo.
- Em uma tendência, posições do grupo observado podem continuar corretas por períodos prolongados; operar contra elas pode perder.

## A ideia (dois gatilhos mecânicos, não opinião)
Dados do [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) mostraram que 56% das contas do leaderboard acumulam prejuízo e cerca de 1 em cada 6 elegíveis quebra em 3 meses. Na Hyperliquid, `clearinghouseState` expõe em tempo real a alavancagem e o preço de liquidação (`liquidationPx`) de contas públicas.

Em vez de operar o tempo todo, o algoritmo ficaria em caixa na maior parte do tempo e agiria apenas em dois cenários:
1. **Excesso extremo de manada (*crowding*):** dezenas ou centenas de contas historicamente voláteis/perdedoras amontoadas no mesmo lado, com alavancagem elevada e *funding* caro contra elas — cenário em que qualquer movimento contrário gera efeito dominó. Complementa [Sinal Contrário das Contas Voláteis](sinal-contrario-volateis-hyperliquid.md).
2. **Pós-cascata de liquidação:** mapear concentrações de `liquidationPx` e observar eventos de fechamento forçado. A hipótese é que parte dos deslocamentos possa ser temporária e seguida de reversão; notícias, condições do book e execução podem produzir outros resultados.

## Por que pode funcionar melhor que copiar vencedores
- **Física de margem em vez de previsão de habilidade:** liquidação forçada é obrigação mecânica do protocolo, não opinião de mercado ([O Que É Previsível](o-que-e-previsivel-hyperliquid.md)).
- **Preço de entrada favorável:** em vez de comprar depois de uma fila de seguidores (como na cópia tradicional), entra-se fornecendo liquidez contra quem foi forçado a encerrar no pior preço.
- **Base estatística maior:** há muito mais contas alavancadas quebrando do que traders de elite persistentes.

## Por que pode falhar
- **"Pegar faca caindo":** se a cascata coincidir com evento fundamental real (hack, notícia macro ou colapso do ativo), o preço continua andando contra a reversão até atingir o stop.
- **Concorrência já existente:** dados de posicionamento e liquidação da Hyperliquid são públicos; outros bots *mean-reversion* e o próprio HLP já competem pelo repique.
- **Retorno irregular:** em semanas calmas de mercado lateral quase não há cascatas relevantes (rendimento perto de zero); o ganho potencial concentra-se em episódios de estresse.

## Como testar (não autorizado; só após a v6 estabilizar)
1. **Sonda offline / observação passiva:** congelar uma amostra de contas alavancadas/perdedoras a partir do cache já coletado (`portfolio-perp-pit.json.gz`), acompanhar `clearinghouseState` + `allMids` + `funding` sem operar, e medir se episódios de *crowding* extremo e quedas acompanhadas de desaparecimento em bloco de posições próximas ao `liquidationPx` preveem reversão líquida após taxas e *slippage*.
2. **Comparação obrigatória:** vencer um gatilho simples baseado apenas em queda brusca de preço (para provar que o mapa de carteiras/liquidações agrega valor além do preço puro).
3. **Orçamento de IP:** qualquer coleta nova exige autorização explícita e respeito ao teto de peso compartilhado com a v5b e a v6 na OCI.

## Resultado da etapa A (2026-12-22): PARAR
O teste *kill-fast* do [plano do Bloco 2](../plans/2026-12-22-hyperliquid-bloco2-pos-cascata.md) rodou offline com velas de 1 h e *funding* de 10 perps (~6 meses, 121 consultas locais). Reverter choques de 1 h ≥ 3σ não pagou os custos: em 24 h, −49 bps por evento líquido no gatilho só de preço (529 eventos) e −92 bps quando filtrado por *funding* extremo (137 eventos). O filtro de manada pública não melhorou nada. Pela regra pré-registrada, a observação ao vivo do mapa de carteiras não é aberta.

Diagnóstico, só descritivo e escolhido depois de ver os dados: comprar depois de queda brusca ficou em +83 bps em 24 h (IC incluindo zero, um dia explicando 53% do ganho), enquanto vender depois de alta brusca perdeu −159 bps. Ou seja, *short squeeze* tende a continuar. Ver o [relatório](../raw/processed/2026-12-22-hyperliquid-bloco2-stage-a-report.md).

**Encerrado em 2026-12-22 por [D-015](../DECISIONS.md):** o Bloco 2 não abre a etapa B; novas frentes de pesquisa ficam pausadas.

## Fonte
- Discussão de ideias fora da caixa entre o fundador e o assistente em 2026-12-22, registrada como hipótese a pedido do fundador.

## Páginas relacionadas
- [Sinal Contrário das Contas Voláteis — Hyperliquid](sinal-contrario-volateis-hyperliquid.md)
- [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
- [Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid](confluencia-especialista-ativo-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Gestão de Risco](gestao-risco.md)
