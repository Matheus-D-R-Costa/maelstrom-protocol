---
titulo: "Troca de Carteiras e Traders que Somem — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: [D-014]
supersede: []
---

# Troca de Carteiras e Traders que Somem — Hyperliquid

Hipótese: parte dos bons traders saca o dinheiro e passa a operar em outra carteira; isso tira traders bons do alcance da seleção e faz o *shadow* perder traders sem aviso.

**Hipótese levantada pelo fundador e detalhada pelo assistente, registrada a pedido do fundador em 2026-12-21. Não testada.** Nenhuma decisão selada é implementada aqui; continua dentro de D-009.

## O que acontece com quem troca de carteira
- **Carteira antiga:** se cessarem a atividade e a variação do PnL medido, pode aparecer com retorno posterior próximo de zero no [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md). Isso depende da métrica e da cobertura; saque não garante PnL estável.
- **Carteira nova:** começa sem histórico e só entra depois de acumular os meses mínimos: 3 no teste "como era na data", 12 na regra de consistência.

## Efeitos esperados
1. **A seleção favorece quem não troca de carteira.** A regra de consistência da v5b exige 12 meses completos na mesma carteira. Um trader bom que troca a cada poucos meses, por privacidade ou para não ser copiado, nunca passa. A v5b só vê os traders bons que ficam num endereço, e não se sabe quantos ficam de fora.
2. **Na cópia ao vivo, o trader some sem aviso.** A carteira copiada só para de operar; o *shadow* não falha, apenas fica sem sinais daquele trader. Pode explicar parte de um Principal parado, sem evidência por enquanto.
3. **A contagem de contas "mortas" pode misturar casos:** perdas, saques e outras causas. Saldo e PnL isolados não identificam automaticamente a causa nem garantem que a métrica de retorno seja indiferente aos fluxos.

## Como detectar (não autorizado)
- **Distinguir perda de saída sem perda grande:** o diagnóstico posterior ao desenho classificou contas por perda observada. Isso é compatível com saque em parte das contas, mas não prova saque, migração ou sua causa; ver medida ao fim da página.
- **Ligar a carteira antiga à nova:** pelos registros de saques, depósitos e transferências de cada conta (`userNonFundingLedgerUpdates`). Transferências internas da Hyperliquid mostram o destino; saques para a blockchain vão para um endereço externo, que pode ou não ser do mesmo dono. É a ideia do [grafo de financiamento](funding-graph.md), pensado para a Solana, aplicada à Hyperliquid. Exige consultas novas.
- **Monitorar a v5b:** um trader do Principal sem atividade por várias semanas, com saque registrado, é candidato a ter migrado.

## O que mudaria se for comum
- **A seleção exigiria ligar carteiras do mesmo dono** antes de contar o histórico, ou aceitaria históricos mais curtos com mais incerteza.
- **O motor precisaria tratar trader sumido como vaga aberta,** não como trader ativo sem posição.

## Sonda *kill-fast* executada — Grafo de Migração (2026-12-22)
Autorizada pelo fundador e executada desta máquina local (IPv4 distinto da OCI; zero interferência em v5b e v6; **107 consultas totais**, todas HTTP 200, nenhum 429, R$ 0). Arquivos brutos em [probe-top20.json](../raw/processed/2026-12-22-hyperliquid-migration-probe/probe-top20.json), [destinations-check.json](../raw/processed/2026-12-22-hyperliquid-migration-probe/destinations-check.json) e [copiability-check.json](../raw/processed/2026-12-22-hyperliquid-migration-probe/copiability-check.json).

**Amostra:** a partir do cache local (`portfolio-perp.json.gz` + `portfolio-perp-pit.json.gz`), foram filtradas **155 contas** com lucro perp acumulado `≥ US$ 200 mil`, pico de saldo `≥ US$ 50 mil`, saldo perp final `< US$ 1 mil` e lucro final `≥ 80%` do pico (saíram no lucro, sem quebrar). A sonda avaliou as **top 20** por lucro perp (US$ 2,3 mi a US$ 19,5 mi).

**Etapa 1 — Rastreabilidade interna (40 consultas: `spotClearinghouseState` + `userNonFundingLedgerUpdates`):**
- **9 de 20 (45%)** enviaram capital diretamente para outras carteiras internas da Hyperliquid (`send`, `subAccountTransfer`, `spotTransfer`, `internalTransfer`), gerando 17 destinos de usuários distintos (excluindo endereços de sistema/bridge `0x2000…`).
- **3 de 20** migraram via bridge HyperEVM (`0x2000…`).
- **8 de 20** fizeram apenas saque externo comum (`withdraw`).

**Etapa 2 — Status ao vivo das 15 principais carteiras destino (45 consultas):**
- Excluindo o HLP Vault (`0xdfc24b07…`), **6 destinos estavam ativos e lucrativos** (saldo efetivo ≥ US$ 10 mil e `perpAllTime > 0`), dos quais **5 não constavam no leaderboard público de 2026-12-21 (`inLB = False`)**:
  - `0xa3b4d5d5…` (`inLB = False`, saldo US$ 1,76 mi, perp PnL +US$ 1,58 mi) e `0xc1da911d…` (`inLB = False`, saldo US$ 1,58 mi, perp PnL +US$ 345 mil): ambas receberam transferências `send` de `0x6df99d59…` em 06/12 e 09/12/2026 (US$ 450 mil e US$ 605 mil).
  - `0xc6ac58a7…` (`inLB = False`, US$ 11,8 mil, +US$ 1,18 mi), `0xd8cfca9c…` (`inLB = False`, US$ 37 mil, +US$ 94 mil), `0xa6fab199…` (`inLB = False`, US$ 128 mil, +US$ 45 mil) e `0x58b27998…` (`inLB = True`, US$ 3,07 mi, +US$ 270 mil).
- Também apareceram destinos no prejuízo (`0x703c6509…` com −US$ 308 mil; `0x8ae4c5b3…` com −US$ 6,54 mi), indicando subcontas de perna perdedora ou estratégia separada.

**Etapa 3 — Checagem de copiabilidade v5b nos 6 destinos ativos (22 consultas):**
- **0 de 6 passaram** no filtro estrito de *swing* da v5b (`≥ 5 ciclos fechados em 30 dias`), mas o diagnóstico revelou três achados relevantes:
  1. **Rastreabilidade confirmada (passou no *kill-fast* técnico):** o grafo interno descobre carteiras/subcontas milionárias ativas que são invisíveis no leaderboard público.
  2. **Position traders / risco de hedge externo:** `0xa3b4d5d5…` e `0xc1da911d…` **não** são HFT (43–59 fills/dia, sem *hedge overlap*), mas tinham `0` ciclos fechados em 30 dias porque carregam posições abertas longas (`SHORT BTC` de US$ 9,22 mi e US$ 8,52 mi). Todas as posições abertas relevantes entre os 6 destinos eram **100% vendidas** (~US$ 31,4 mi em *short* de BTC, ETH, HYPE e BCH), reforçando o risco de *hedge* fora da Hyperliquid ou *basis/funding* (consistente com o beta negativo ao BTC visto no [relatório do Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)).
  3. **Grafo como filtro antifalsa-confluência:** `0xa3b4d5d5…` e `0xc1da911d…` pertencem ao mesmo originador (`0x6df99d59…`); sem grafo, pareceriam duas baleias independentes vendendo BTC juntas.

**Veredito parcial da sonda top-20:** técnica confirmada, copiabilidade não demonstrada; ficou pendente checar a faixa média, onde se esperava mais *swing* e menos *basis* institucional.

## Fechamento na faixa média (2026-12-22)
Autorizado pelo fundador e executado desta máquina local (IPv4 distinto da OCI; v5b e v6 intocadas) com o script `tools/hyperliquid/migration_probe.py` (4 testes), mesmos critérios de saída no lucro (pico de saldo ≥ US$ 50 mil, saldo perp final < US$ 1 mil, lucro final ≥ 80% do pico), faixa de PnL perp **US$ 200 mil a US$ 1 milhão**: **123 candidatas**, **20 sorteadas** com semente `20261222`. **73 consultas**, todas HTTP 200, zero 429, R$ 0. Dados em [probe-mid20.json](../raw/processed/2026-12-22-hyperliquid-migration-probe/probe-mid20.json).
- **Rastro de saída:** 12 de 20 (60%) transferiram ≥ US$ 10 mil para outra carteira interna (39 destinos distintos); 4 só via bridge HyperEVM; 1 só saque externo; 3 sem saída identificável (uma com o ledger cortado em 2.000 linhas).
- **Destinos:** checados os 15 maiores (90% dos US$ 27,9 mi transferidos, cobrindo 8 das 12 origens). A maioria eram carteiras de passagem, com saldo ≈ 0 hoje. Só **2 ativos e lucrativos**, e **os 2 já estão no leaderboard** (`inLB = True`). **0 ativos e lucrativos fora do leaderboard.**
- **Copiabilidade v5b:** **0 de 2** passaram (uma com 100 fills/dia e saltos; outra sem ciclos fechados, posições abertas em HYPE e ZEC).
- **Limite:** 24 destinos menores (10% do valor) não foram checados.

**Veredito do Bloco 3 (2026-12-22):** **rastreável, mas sem *swing* copiável.** Nas duas faixas, o grafo interno encontra para onde o dinheiro vai, mas nenhum destino passou no filtro de copiabilidade (0/6 nas mega-baleias, 0/2 na faixa média), e na faixa média nenhum destino ativo estava fora do leaderboard. Pela regra fixada pelo fundador antes da sonda ([D-014](../DECISIONS.md)), o Bloco 3 está encerrado e não recebe mais tempo de pesquisa.

## Fonte
- Pergunta do fundador em 2026-12-21 sobre traders que "sacam o dinheiro e somem, trocam de carteira", e explicação do assistente, registradas como hipótese a pedido do fundador.
- Expansão da sonda *kill-fast* do grafo de migração na conversa entre fundador e assistente em 2026-12-22.

## Páginas relacionadas
- [Funding Graph](funding-graph.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)

**Primeira medida (2026-12-21):** entre contas elegíveis que morreram até dezembro, cerca de um terço quebrou (perda ≥ 50% do saldo do corte) e dois terços saíram sem perda grande, compatível com saque ou troca de carteira. Isso não prova migração: só mostra que a maioria das contas "mortas" não morreu por perda. Ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).
