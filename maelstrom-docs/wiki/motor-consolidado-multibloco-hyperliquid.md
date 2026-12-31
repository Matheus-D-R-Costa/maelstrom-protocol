---
titulo: "Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-31
decisoes: [D-014, D-015, D-017, D-018, D-019, D-020, D-021, D-022, D-023, D-024, D-057]
supersede: []
---

# Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid

Hipótese arquitetural: evoluir a pesquisa da Hyperliquid para um sistema quantitativo multi-bloco onde cada sensor/estratégia é validado isoladamente antes de entrar num único motor consolidado com *netting* global, orçamento de risco e proteção unificada — potencialmente empacotado como Vault ou ferramenta com Builder Code.

**Visão exploratória discutida entre fundador e assistente em 2026-12-22, registrada como hipótese a pedido do fundador. Não é arquitetura aprovada nem reabre D-007.** Continua subordinada a D-009 e a [D-057](../DECISIONS.md) (que revogou a trava "sem v7" de D-012 em 2026-12-31, mantendo v5b, v6 e o gravador D-040 intocados até 19–21/01 e exigindo plano pré-registrado e aprovação explícita para qualquer v7).

## Qual problema esta visão tenta resolver
Substituir o copy trading ingênuo (escolher poucos "gênios" olhando o retrovisor do leaderboard, pagar taxa *taker* atrasada em cada trade e sofrer com hedge externo, troca de carteira ou tombos coletivos) por engenharia quantitativa de portfólio baseada em dados públicos *on-chain* da Hyperliquid.

## Princípio de validação: testar separado, combinar só o aprovado
Misturar blocos não testados de uma vez esconde qual peça gera valor e qual vaza retorno (um bloco bom misturado a dois ruins pode somar zero). A sequência hipotética prevê validar cada bloco sozinho primeiro:
- **Bloco 1 (v5b/v6; D-057):** a [v5b](rotacao-filtros-hyperliquid.md) copia sinais em livros separados e bloqueia sinais contrários; a [v6](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md) propõe índice de contas filtradas por PnL e copiabilidade, com posições agregadas, peso por risco e travas. São estruturas distintas.
- **Bloco 2 (encerrado em 2026-12-22, [D-015](../DECISIONS.md)):** excesso extremo de manada e reversão pós-cascata de liquidações; a etapa A deu PARAR ([Pós-Cascata de Liquidações e Anti-Copy](pos-cascata-liquidacoes-hyperliquid.md), [Sinal Contrário das Contas Voláteis](sinal-contrario-volateis-hyperliquid.md)).
- **Bloco 3 (encerrado em 2026-12-22, [D-014](../DECISIONS.md)):** grafo de migração, rastreável mas sem *swing* copiável, para localizar carteiras novas de traders lucrativos antes do *crowding* ([Troca de Carteiras e Traders que Somem](troca-carteiras-hyperliquid.md)).
- **Camada opcional de base mecânica (*yield stacking*):** evitar capital ocioso rendendo zero em semanas sem sinal, alocando a base da margem em fluxo mecânico não direcional (como arbitragem de *funding* delta-neutro ou liquidez/HLP) e rodando apenas os blocos táticos aprovados por cima, com orçamento de risco estrito. **Carry de *funding* testado offline em 2026-12-22: PARAR.** O melhor resultado foi 5,9% a.a. líquido sobre o capital total (rotação nas 10 moedas, custo maker) e 5,0% no Core 4, abaixo do piso de 8% ([relatório](../raw/processed/2026-12-22-hyperliquid-funding-carry-report.md)).
- **Bloco de tendência e momentum (testado offline em 2026-12-22, [D-017](../DECISIONS.md)): PARAR fora da amostra.** Nos 192 dias das 10 moedas de hoje, a força relativa (M2) passou com +62,9% a.a. ([relatório](../raw/processed/2026-12-22-hyperliquid-momentum-report.md)), mas de 2023 a 2026, com universo Top 10 escolhido na data e as 58 moedas delistadas incluídas, M1 deu −5,7% a.a. e M2 +1,1% a.a. no custo base ([relatório](../raw/processed/2026-12-22-hyperliquid-momentum-oos-report.md)). O giro de 340× a 400× em 4 anos consome o sinal; com custo maker (diagnóstico), a M2 ficou positiva nos 4 anos, mas com Sharpe 0,57. Lição: amostra curta com as moedas sobreviventes infla o resultado. O teste final de momentum lento ([D-018](../DECISIONS.md)), com retorno de 30 dias e troca a cada 14 dias, reduziu o giro para ~146× mas também deu PARAR: S1 +5,4% e S2 +6,2% a.a. no custo base, com Sharpe ≤ 0,35, ganho concentrado em 2023 e numa moeda ([relatório](../raw/processed/2026-12-23-hyperliquid-momentum-lento-report.md)). **Frente de momentum encerrada.**
- **Fator tamanho/diluição (testado offline em 2026-12-23, [D-019](../DECISIONS.md)): PARAR por margem estreita.** Comprar 25% BTC e 25% ETH e vender uma cesta igual das moedas 31–70 por volume, trocando a cada 30 dias, rendeu +10,4% a.a. com Sharpe 0,55 de jun/2023 a dez/2026 no custo base, na versão pura (G1) e com filtro de *funding* (G2). Só 2 de 4 anos foram positivos ([relatório](../raw/processed/2026-12-23-hyperliquid-fator-tamanho-report.md)). A ponta vendida tem sinal (+36 pp, um terço em *funding*) e protege em quedas: −24% de queda máxima contra −68% do BTC. Mas 2023 perdeu ~17%, e 2026 é negativo. Limite: 51 moedas não têm *funding* na API em parte de 2023. Preenchendo essa lacuna, a G2 iria no máximo a INCONCLUSIVO, nunca a PASSAR. **Frente encerrada pelo fundador ([D-020](../DECISIONS.md)).**
- **Arbitragem de *funding* Hyperliquid × Binance, Etapa A (testada offline em 2026-12-23, [D-021](../DECISIONS.md)): INCONCLUSIVO.** Vender o perp onde o *funding* é maior e comprar na outra exchange, com até 5 moedas do Top 30, rendeu no custo maker (12 bps nas 4 pernas) +17,0% a.a. (X1) e +15,1% (X2) sobre o capital, em 1,0×. No taker (40 bps), +7,1% e +8,8% ([relatório](../raw/processed/2026-12-23-funding-cross-exchange-report.md)). O prêmio se esgotou: o |*spread*| mediano caiu de 25,7% a.a. em 2023 para 5,3% em 2026, e 2025–2026 ficaram perto de zero no maker e negativos no taker. Em 78% das entradas o lado vendido foi a Hyperliquid. Sem *basis* de preço nem risco de liquidação. **Frente encerrada pelo fundador ([D-022](../DECISIONS.md)), sem Etapa B.**
- **Índice curado de *User Vaults* contra 100% HLP (testado offline em 2026-12-23, [D-023](../DECISIONS.md)): PARAR.** Um Meta-Vault escolhendo *User Vaults* mês a mês, sem olhar o futuro e com os 623 vaults fechados incluídos, perdeu −76% (todos os elegíveis), −30% (PnL > 0, peso 1/vol) e −25% a.a. (Top 10 retorno/risco), depois de 10% para o líder e 1% + 5% do Meta-Vault. O HLP rendeu +17,2% a.a. com Sharpe 2,48 ([relatório](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md)). O sinal se mantém com Modified Dietz (−14% a −56%). O HLP é a barra a bater. **Frente encerrada pelo fundador ([D-024](../DECISIONS.md)).**

## O que faz o motor consolidado final
Se mais de um bloco demonstrar valor líquido positivo (ou redução comprovada de risco) em testes limpos fora da amostra, um único livro no topo substitui múltiplos bots independentes:
1. **Recebe a carteira-alvo de cada bloco aprovado** (por exemplo, Bloco 1 pede `+12%` em BTC e Bloco 2 pede `−8%` em BTC).
2. ***Netting* global antes de executar:** soma as posições alvo por ativo (`+12% − 8% = +4%`), anulando ordens opostas sem pagar taxa ou *slippage* duplicados.
3. **Execução mais barata (hipótese futura):** em blocos que não dependem de latência de segundos (como rebalanceamentos periódicos de 5 min), testar ordens limite (*maker*/post-only) para reduzir custos frente à execução *taker*.
4. **Alocação por risco e escudo global único:** distribui peso conforme volatilidade de cada bloco e aplica limites globais na conta inteira (teto por ativo, trava de direção líquida, alvo de volatilidade e *kill-switch* único).
5. **Empacotamento em produto e expansão multichain (condicional à validação):** caso o conjunto entregue retorno líquido consistente em dólar, pode ser operado como Vault nativo ou interface com Builder Code ([Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)), removendo o teto imposto por uma banca própria pequena. Somente após concluir a tese na Hyperliquid, a visão exploratória prevê avaliar um eventual **Motor 2** descorrelacionado em mercados de previsão *on-chain* ([Mercados de Previsão e Visão Multichain](mercados-predicao-multichain.md)).

## Calibração realista de expectativas e rotação
Discussão registrada para evitar retorno a premissas infladas ([Premissas Financeiras e Evidência](premissas-financeiras.md)):
- **Por que `+10%/mês` no histórico das 1.084 contas da v6 (`+10,5%/mês` mediano nos últimos 12 meses) não vira `+10%/mês` para frente:** o número histórico sofre de viés de seleção/sobrevivência e pode refletir alavancagem. No teste "como era na data", que reduz parte do viés mas mantém limites de cobertura, contas com `perpAllTime` ≥ US$ 50 mil tiveram medianas trimestrais de −0,7%, +5,8% e −1,8%, e médias negativas nos três cortes quando o ganho é limitado a +100% ([relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)).
- **Rotação é hipótese de controle de risco, não garantia de retorno:** rebaixar por perda recente piorou o resultado nas simulações por *whipsaw*. Rotação por mudança de comportamento ou risco pode ser investigada, mas não foi validada como proteção ([Séries](series-promocao-rebaixamento-hyperliquid.md) e [Motor de Pesos](motor-pesos-hyperliquid.md)).
- **Ordem de grandeza sem comprovação:** `+1%` a `+3%/mês` líquido foi mencionado apenas como referência subjetiva, não meta nem previsão. Retornos táticos podem ser irregulares. Metas elevadas exigem demonstrar suas fontes de retorno, custos, capacidade e riscos; nenhuma regra universal sobre alavancagem é demonstrada aqui.

## Caminhos alternativos conceituais caso `v5b` e `v6` falhem (hipótese — `D-057` aberta para `v7`)
Se `v5b` e `v6` falharem nos 30 dias, ajustar apenas parâmetros superficiais de uma `v6` idêntica continuaria sendo má prática; porém, com a revogação da trava "sem v7" em [D-057](../DECISIONS.md), novas arquiteturas de copy trading (ex.: *Copy de Transições de Hedge*, confluência, anti-copy ou execução revisada) permanecem abertas mediante plano pré-registrado e autorização explícita do fundador. Em exercício exploratório solicitado pelo fundador (sem autorizar execução), três rupturas conceituais distintas foram mapeadas e ordenadas para eventual decisão futura:

1. **Força Relativa Assimétrica Lenta + Execução *Maker* (prioridade 1 se revisitar Hyperliquid):** reaproveitar o motor de risco da `v6` trocando carteiras por mecânica de mercado — *Long* nos 2–3 líderes mais fortes do Top 8 contra *Short* em cesta pulverizada de 10–20 altcoins fracas/inflacionárias (posições 11–50), com rebalanceamento lento (quinzenal/mensal) e ordens limite para eliminar o giro de `340×–400×` que matou `M1/M2` ([Vaults de Referência](vaults-referencia-hyperliquid.md)). Testável *offline* sobre os 27,2 MB de 2023–2026 já em disco, mediante autorização explícita.
2. **Sniper de Confluência Rara + Alta Convicção (prioridade 2 se ainda buscar sinal em carteiras):** ficar ~85%–90% do tempo em caixa e operar apenas quando ≥ 3–5 contas independentes entram na mesma direção em janela curta, com tamanho ≥ 2× o habitual e histórico positivo naquele ativo ([Confluência e Especialista por Ativo](confluencia-especialista-ativo-hyperliquid.md)), cortando ~90% do giro — avaliável *offline* nos próprios logs de 30 dias gravados por `v5b`/`v6`.
3. **Mudança de arena ou modelo de negócio (prioridade 3):** migrar pesquisa para mercados ineficientes de baixa capacidade ([Mercados de Previsão / Polymarket](mercados-predicao-multichain.md)) ou pivotar a engenharia já construída para infraestrutura/ferramenta não-custodial monetizada por volume ([Builder Code / SaaS](monetizacao-hyperliquid.md)), onde o usuário escolhe as estratégias sem depender de um único *alpha* proprietário.

## Fonte
- Conversa entre o fundador e o assistente em 2026-12-22 sobre expectativas realistas, rotação comportamental, ideias fora da caixa e arquitetura quantitativa multi-bloco.

## Páginas relacionadas
- [Maelstrom — Produto e Escopo](produto-maelstrom.md)
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid](pos-cascata-liquidacoes-hyperliquid.md)
- [Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid](confluencia-especialista-ativo-hyperliquid.md)
- [Troca de Carteiras e Traders que Somem — Hyperliquid](troca-carteiras-hyperliquid.md)
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](mercados-predicao-multichain.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Gestão de Risco](gestao-risco.md)
