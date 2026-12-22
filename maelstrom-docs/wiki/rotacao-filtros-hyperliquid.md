---
titulo: "Rotação Contínua e Filtros Anti-Hedge — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Rotação Contínua e Filtros Anti-Hedge — Hyperliquid

Princípios de seleção e risco, separação `perpAllTime` vs *spot*, bloqueio de sinais opostos na v5b e histórico dos shadows Hyperliquid.

**Hub:** conecta seleção, validação e risco. **Consulta somente leitura em 2026-12-22 às 14:59 UTC:** v4 inativa, v5b ativa; o serviço `maelstrom-shadow-v6.service` não foi encontrado. O [plano da v6](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md) registra triagem autorizada e iniciada, cujo andamento não foi verificado nessa consulta. D-007/D-009 permanecem seladas.

## Por que o produto é o motor de rotação (e não 10 carteiras fixas)
Carteiras individuais têm prazo de validade: traders sacam capital, trocam de subconta, mudam de estilo (viram HFT ou martingale) ou perdem o *edge* em novos regimes. Uma lista fixa de 10 endereços é temporária; um **motor estilo índice / multi-gestor** é perene se combinar regras frias de entrada, pausa e substituição:

- **Expulsão automática (*circuit breaker* por carteira):** pausar ou remover carteiras que ficarem inativas por X dias, estourarem fills/dia (HFT), começarem a adicionar em prejuízo (martingale) ou atingirem drawdown/stops seguidos acima do limite individual.
- **Rebalanceamento periódico (ex.: quinzenal/mensal):** re-executar o funil por consistência real nos fills (ciclos fechados, *profit factor*, estabilidade por janela), evitando rotação semanal excessiva que "compra topo e vende fundo" de traders.

## Filtros anti-hedge (aprendizado ao vivo da v4)
Nos dois primeiros dias do *forward shadow* v4 na OCI, a consulta ao vivo de `clearinghouseState` diferenciou dois casos práticos no grupo Controle:
- **Carteira *Long/Short* (Controle #4, `0x03ed2f4e…`):** abriu `SHORT UNI` enquanto mantinha +US$ 95,7 mil em longs (ETH/DeFi) contra −US$ 74,1 mil em shorts (BTC/UNI). O short em `UNI` era apenas **2,3% do livro bruto** — copiar uma perna isolada de um *pair trade* expõe o seguidor a risco direcional sem proteção.
- **Carteira direcional pura (Controle #8, `0xaf9eb4f8…`):** abriu `LONG HYPE` como única posição aberta (~2,2x efetivo), perfil limpo para copy.
- **Scalp curto (Controle #2, `0x9302d357…`):** trade de ~5,5 min em `HYPE` (+0,18% bruto) teve **metade do lucro consumida pela taxa taker** (9 bps round-trip), reforçando a exigência de *hold* longo.

**Implementação realizada na v5 / v5b (sem mexer na v4):**
1. **Na seleção (origem):** teto de posições simultâneas reduzido de `≤ 10` para **`≤ 3` posições abertas**, mínimo de ciclos fechados em 30d elevado de `3` para **`5`**, exclusão de contas com *long* e *short* abertos simultaneamente (`long_short_now`) e exclusão de contas com mais de **`10%`** do tempo posicionado em 30d mantendo pernas opostas abertas (`opposite_overlap`).
2. **Em tempo real (guarda de abertura):** consulta de `clearinghouseState` (peso 2 na API) antes de reservar entrada, registrando snapshot auditável (`kind: "guard"`) e pulando sinais quando houver `> 3` posições, *long/short* simultâneo ou perna menor que **`12%`** (`MIN_LEG_FRACTION = 0.12`) do livro bruto do trader.

## Netting, diversificação e capacidade
- **Sinais opostos:** na v5b, `try_reserve` rejeita a nova posição contrária (`netting_opposite`); não reduz a posição já aberta. Na v6, a compensação das carteiras-alvo por ativo é uma regra distinta proposta no plano.
- **Alocação por fatias (ex.: 20% por trade, máx. 4 simultâneos):** pode reduzir concentração, mas volatilidade, drawdown, Sharpe e expectativa dependem de correlação, custos e tamanho das exposições; não há garantia de melhora.
- **Teto de capacidade (*crowding*):** em TVL alto, entradas simultâneas em altcoins menores geram *slippage* próprio no `l2Book`, exigindo teto de TVL ou fatiamento de ordem.

## Atenção à latência de ponta a ponta

Na observação de 2026-12-21, três sinais do Controle v5b levaram aproximadamente **28,9 s, 29,0 s e 41,6 s** entre o fill do alvo e a detecção. Os atrasos simulados de **3 s/5 s são adicionais após a detecção**, não o atraso total. O polling sequencial, o intervalo configurado de 45 s e o orçamento de chamadas ajudam a explicar a ordem de grandeza, mas a contribuição de cada componente não foi medida.

Antes de interpretar rentabilidade copiável ou propor uma nova versão, manter este risco visível e avaliar distribuição da latência total, sinais perdidos, preços executáveis após detecção e custos. As três observações não caracterizam a distribuição completa. Preservar a v5b e seus dados ao comparar eventuais mudanças; corrigir erro de medição identificado não implica alterar silenciosamente o experimento.

Fonte: consulta somente leitura aos eventos do shadow v5b na OCI em 2026-12-21 e implementação `forward_shadow.py`; valores observados não representam ordens reais.

## Proposta em avaliação: v6 de latência e aposentadoria da v4 (2026-12-21)

**Registro histórico de recomendação de IA, não decisão do fundador.** Em 2026-12-22 D-011 aposentou a v4 e o fundador adotou uma v6 de índice amplo diferente desta proposta de latência; ver [plano da v6](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md). A fotografia e a recomendação abaixo preservam o que era conhecido em 2026-12-21.

**Divergência exposta.** A primeira resposta recomendou esperar antes de abrir uma v6. O fundador questionou: se o gargalo é de engenharia e pode ser corrigido, por que não corrigir? A recomendação foi revista: esperar vale para **nova seleção de traders** (cada reseleção sobre as mesmas 1.970 contas aumenta o risco de ajuste ao acaso), mas **não** para uma v6 que preserve a watchlist v5b e só encurte a detecção.

**Fotografia observada em 2026-12-21 (leitura somente leitura na OCI, 15:29–15:35 UTC):**
- Ambos os serviços ativos, 0 reinícios. v4: 11 sinais, 16 entradas, 8 saídas (−US$ 0,41); 46 erros HTTP 502/504, o último em 2026-12-19, sem avaliação de sinais perdidos. v5b: 5 sinais, 18 entradas, 0 saídas.
- **Nenhuma entrada do Principal** em nenhuma das duas (a v4 teve um sinal de fechamento do Principal, de posição que o livro não tinha). Sem entradas do Principal não há comparação com o Controle.
- Posições abertas do Controle, marcadas a mercado no último `mark` (não realizado, sem taxa de saída nem funding): v5b TAO long `0x54eef5fa…` −1,75%, ENA long `0xb7658d7c…` −0,86%, BTC short `0x2fd0115e…` +0,14%; v4 UNI short `0x03ed2f4e…` +3,53% (perna isolada de um *pair trade*, ver acima) e HYPE long `0xaf9eb4f8…` −0,72%.
- Latência de detecção (amostras, não distribuição): v5b 24,1–42,8 s em 5 sinais (mediana 29,0 s); v4 0,4–24,8 s nos 6 últimos sinais (mediana ~20,7 s). O polling de estado a cada 45 s da v5b é compatível com a ordem de grandeza, mas a contribuição de cada componente continua não medida.

**O que essa antiga proposta de v6 seria.** Mesma watchlist congelada da v5b (`SHA-256 847387df…`), sem reselecionar, com detecção mais rápida para isolar latência. Na estimativa de 2026-12-21, 20 traders a 10 s custariam cerca de 240 de peso/min só em estado, além de fills, contra ~804/min da v4 naquela época; a v4 foi depois aposentada. A v6 atualmente planejada é diferente, conforme o aviso acima.

**Aposentar a v4 (proposta).** Libera orçamento de IP e o Principal dela nunca abriu posição (6 de 10 traders eram lucro de spot, ver acima). Contra: é o experimento planejado para 14–30 dias (iniciado em 2026-12-19; 14 dias fecham em 2027-01-02) e hoje é a única amostra com saídas fechadas, só do Controle. Se parar, fazer antes o backup dos logs do guia de deploy, preservar os dados e registrar data e motivo.

**Antes de escolher o intervalo da v6:** medir de onde vêm os 24–43 s (intervalo de polling, consultas sequenciais, latência da API) e quantos sinais não foram vistos, reconciliando com os fills reais dos traders.

## Expectativa e avaliação da v5b (registradas em 2026-12-21, antes de qualquer resultado do Principal)
Registradas a pedido do fundador depois do [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md). São critérios sugeridos pela IA e aceitos para registro, não uma decisão selada; não alteram a v5b, que segue rodando como está.

**Expectativa prévia: Principal − Controle ≈ 0.** No momento do registro, o Principal passava por duas camadas adicionais: pré-filtro de PnL acumulado e consistência com ranking. O Gate não encontrou vantagem confiável da consistência. O teste posterior da camada de PnL foi favorável na primeira amostra, mas INCONCLUSIVO na amostra “como era na data”; ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md). Uma diferença observada não prova habilidade e exige análise de concentração e incerteza.

**Datas.** Leitura intermediária em **2027-01-04** (14 dias), só descritiva, sem veredito, salvo falha operacional. Avaliação em **2027-01-20** (cerca de 30 dias de execução).

**Na avaliação:**
- **INCONCLUSIVO** se o Principal tiver menos de 30 trades fechados ou menos de 3 traders com trades fechados. Nesse caso decidir se estende o prazo, sem mudar a watchlist.
- **Desfavorável** se o Principal tiver líquido ≤ 0 no cenário base. Nesse caso não investir mais engenharia (v6, reseleção) na linha "copiar indivíduos" sem nova evidência.
- **Compatível com edge, não prova**, se ao mesmo tempo: líquido positivo nos cenários base e pessimista; Principal acima do Controle em pelo menos 2 dos 3 formatos de livro; nenhum trader acima de ~40% do resultado; e os próprios traders ainda lucrando nas contas deles no período (para separar perda de edge de custo de execução).
- Em qualquer caso, registrar sinais perdidos e latência mediana.

**Reteste fora da amostra.** Os meses de dez/2026 a fev/2027 ainda não aconteceram. Variações do filtro só devem ser testadas se forem fixadas antes, e aplicadas a esses meses em março de 2027, junto com a regra atual.

**Fotografia da v5b em 2026-12-22 às 14:59 UTC:** o `state.json` registrava zero posições e zero PnL realizado nos livros do Principal; no Controle, TAO long, ENA long e BTC short seguiam abertos em livros paralelos, com zero PnL realizado. Os eventos lidos não registravam saídas ou erros; três sinais do Controle foram rejeitados pela guarda em cada livro. O PnL das posições abertas e sinais perdidos não foram calculados nesta consulta. São observações simuladas, não resultado líquido de carteira nem evidência de vantagem.

**Lacunas:** avaliar distribuição da latência, reconciliação de sinais perdidos, PnL aberto e realizado com custos e comparação Principal × Controle. Os 46 erros 502/504 da v4 registrados em 19/12 ainda não foram reconciliados com sinais faltantes. D-013 determina decidir na ocasião se uma avaliação de 30 dias for inconclusiva, sem classificar automaticamente como falha ou autorizar extensão.

Estimativa de IA sem base estatística: a chance de edge real após custos, antes estimada em cerca de 1 em 5, ficou **menor** depois do Gate v5b; não há número novo que se sustente.

Fonte: consultas somente leitura aos eventos e `state.json` dos shadows v4 e v5b na OCI em 2026-12-21, leitura desta página e a conversa com o fundador. Valores observados não representam ordens reais.

## Diagnóstico `allTime` vs `perpAllTime` e evolução v4 → v5 → v5b
1. **Consulta inicial `allTime` (spot + perps misturados):** os 10 traders do Principal da v4 apresentavam 160 meses positivos contra 94 negativos (~63%), mediana mensal bruta de +5,97% a.m., mas alta correlação e 9/10 concentrados em `HYPE`.
2. **Por que a v4 enganava e por que a 1ª tentativa da v5 parou ([relatório v5](../raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5.md)):**
   - Ao trocar `allTime` exclusivamente por **`perpAllTime`** (histórico puro de perpétuos na API `portfolio`, descartando meses parciais e meses com saldo perp médio < US$ 10 mil) e exigir ≥ 12 meses completos, ≥ 60% de meses positivos, mediana > 0 e melhor mês ≤ 50% do PnL de 12m, **6 dos 10 traders do Principal da v4 reprovaram em consistência pura de perps** (o lucro aparente do leaderboard vinha de valorização *spot* de `HYPE` ou de um único mês de sorte), **1 reprovou nos três filtros anti-hedge** (`#8`) e **1 saiu do teto de US$ 5 mi** por saldo *spot* (`#1`). Apenas 2 da v4 (`0x2a21cc…` e `0x5db22b…`) sobreviveram.
   - Com `MAX_PORTFOLIO_CANDIDATES = 400` (apenas 20,3% das 1.971 contas do pré-filtro), saíram **5** aprovados (< mínimo pré-registrado de 6), levando à **parada honesta** sem relaxar nenhum filtro.
3. **Por que a v5b fechou `10 × 10` e subiu em paralelo na OCI ([relatório v5b](../raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5b.md)):**
   - Com autorização explícita do fundador para ampliar **apenas o alcance de busca** (`MAX_PORTFOLIO_CANDIDATES` de 400 → 2.000, cobrindo 100% das `1.970` contas elegíveis sem relaxar nenhum limiar de qualidade), 93 contas passaram em consistência perp (4,72%) e **10 Principal + 10 Controle pareados 1-para-1 em `[0,5×, 2,0×]` de `accountValue`** foram congelados em [watchlist v5b](../plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json) (`SHA-256 847387df…`, 2.455 chamadas, 0 HTTP 429).
   - **Ganhos estruturais medidos na v5b vs v4:** mediana `accountValue` Principal × Controle caiu de `14,1×` (US$ 1,33 mi × US$ 94 mil) para **`1,25×`** (US$ 196,9 mil × US$ 157,2 mil); concentração em `HYPE` caiu de **90% para 50%**; correlação mensal média par-a-par ficou em **`+0,096`**; overlap *long/short* é **`0,0%` em 9/10** do Principal; e ciclos fechados em 30d subiram de **61 para 159** (~2,6× mais sinais).
   - **Isolamento e orçamento de IP na OCI em 2026-12-21:** a v5b foi implantada em `~/maelstrom-v5` com 12 livros, em paralelo à v4. Naquela fotografia, a v4 consumia ~804 de peso/min; a v5b usava polling primário de 45 s e teto efetivo de 220. A v4 foi posteriormente aposentada por D-011; esses valores não são o orçamento atual medido.

## Backlog para eventual `v6` (somente após observar 7–14 dias de dados reais da `v5b`)
Três melhorias estruturais identificadas ao revisar a `v5b`, mantidas em espera deliberada:

1. **Piso de margem por ciclo (`perp_pnl / perp_volume`) acima da fricção *taker*:** contas muito constantes mas de giro alto (ex.: `#2` da `v5b` em `kPEPE`, com 58 ciclos/mês e mediana `+2,54%/m`) podem operar como *maker* com margem média por trade estreita demais para absorver `9 bps` *taker* + *spread* do seguidor. Exigir um piso mínimo de `perp_pnl / perp_volume` (ex.: ≥ 25–30 bps por lado) cortaria perfis sensíveis à taxa *taker*.
2. **Acompanhamento de realizações parciais relevantes:** hoje o simulador entra na transição `0 → != 0` e só encerra quando o alvo zera `100%` (`!= 0 → 0`). Se o alvo realizar 70% do ganho no topo e devolver o restante até o ponto de entrada, o seguidor atual perde a realização principal.
3. **Separar saldo perp puro já no `stage1`:** o `accountValue` do arquivo público do leaderboard soma *spot + perps*, o que excluiu contas cujo saldo perp é elegível (< US$ 5 mi), mas cujo patrimônio *spot* ultrapassa o teto de US$ 5 mi (caso do `#1` da v4, com ~US$ 961 mil em perps e ~US$ 4,42 mi em *spot*).

**Por que NÃO subir uma `v5c` antes dos dados da `v5b`:**
- **Orçamento de IP na OCI (`1.200/min`):** `v4` (~804/min) + `v5b` (~100/min em regime, teto 220/min) já ocupam ~75%–85% da margem segura do IP; uma 3ª instância simultânea na mesma VM elevaria o risco de `HTTP 429` sobre a `v4`.
- **Avaliação *offline* gratuita nos logs da `v5b`:** os próprios `.jsonl` da `v5b` permitirão medir por carteira o impacto real de giro alto (*maker → taker*) sem chutar parâmetros no escuro.
- **Disciplina contra *data snooping*:** empilhar variantes antes de observar trades reais fora da amostra aumenta o risco de escolher ruído por acaso.

## Fonte
- Observações operacionais do *forward shadow* v4 na OCI e consultas públicas em 2026-12-19/20: [síntese da conversa](../raw/processed/2026-12-20-conversa-hyperliquid-vault-defi-rotacao.md).
- Implementação, parada honesta da v5, congelamento da v5b e deploy paralelo: [relatório v5](../raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5.md), [relatório v5b](../raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5b.md) e [watchlist v5b](../plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json).
- Contexto da v4 congelada: [relatório v4](../raw/processed/2026-12-18-hyperliquid-shadow-select-report-v4.md) e [guia de deploy OCI](../plans/2026-12-18-hyperliquid-shadow-oci-deploy.md).

## Páginas relacionadas
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Gestão de Risco](gestao-risco.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Triagem Spot — Compradores de Projetos Novos na Hyperliquid](triagem-spot-hyperliquid.md)
