# Momentum lento: teste final offline S1 e S2 (Hyperliquid)

**Status:** **executado em 2026-12-23, veredito PARAR; frente de momentum encerrada** ([relatório](../raw/processed/2026-12-23-hyperliquid-momentum-lento-report.md)): custo base S1 +5,4% a.a. (Sharpe 0,32), S2 +6,2% a.a. (Sharpe 0,35). Plano pré-registrado em 2026-12-23 **antes** de qualquer simulação de S1 ou S2. O fundador autorizou **um único** teste final offline, só com estas duas variantes fixas e sem busca em grade ([D-018](../DECISIONS.md)). Usa apenas os 27,2 MB já em disco do [teste fora da amostra](2026-12-22-hyperliquid-momentum-oos.md), conferidos pelo `manifest.json`. **Zero consultas à API.** v5b e v6 não são tocadas. Papel, R$ 0, sem capital nem ordens (D-009).

## Motivação
No teste fora da amostra ([relatório](../raw/processed/2026-12-22-hyperliquid-momentum-oos-report.md)), M1 e M2 deram PARAR porque o giro de 340× a 400× em 4 anos consumiu o sinal. No Top 10, a ponta comprada da M2 ganhou e a vendida empatou. No Top 20, a comprada perdeu −22,6 pp e a vendida ganhou +14,4 pp. Este teste pergunta se um sinal mais lento, com menos giro, sobrevive aos custos.

## Variantes (somente estas duas)
- **S1, momentum lento no Top 10 (teste limpo de redução de giro):**
  - mesma estrutura da M2 no Top 10 point-in-time: 3 compradas e 3 vendidas, 50% / 50% do bruto (1/6 cada);
  - retorno de **30 dias** (em vez de 14);
  - carteira refeita **a cada 14 dias** (em vez de 3).
- **S2, assimétrica (hipótese pós-diagnóstico, não fora da amostra):**
  - comprada (50% do bruto): as **3 mais fortes** em retorno de 30 dias dentro do **Top 10** do dia, 1/6 cada;
  - vendida (50% do bruto): as **5 mais fracas** em retorno de 30 dias dentro das **posições 11 a 20** do dia, 1/10 cada;
  - mesmo retorno de 30 dias e troca a cada 14 dias.
  - Nasceu depois de ver o diagnóstico do Top 20. Por isso, mesmo passando, o máximo que ela aprova é um **shadow ao vivo** futuro, que exigiria autorização própria.

## Regras comuns (iguais às já testadas, exceto o retorno de 30 dias e a troca a cada 14 dias)
- Universo point-in-time de `universe.json` (Top 10 e Top 20 por volume em dólar de 30 dias). As posições 11 a 20 são as moedas do Top 20 do dia que não estão no Top 10.
- Só entram no ranking moedas com fechamento no dia da decisão e 30 dias antes.
- Se faltarem elegíveis (menos de 6 no Top 10 para S1; menos de 3 no Top 10 ou menos de 5 nas posições 11 a 20 para S2), a carteira fica zerada até a próxima troca.
- Entre trocas, a carteira escolhida é mantida mesmo que a moeda saia do universo.
- Alvo de volatilidade de 2,1%/dia sobre os 14 dias anteriores da carteira sem escala, 0,5 de exposição nos primeiros 14 dias, teto bruto de 100% e faixa de 10%. Tudo igual à M2.
- **Início:** primeiro dia, a partir de 2023-01-30, com o dia ≥ 30 da série, 10 moedas no Top 10 e 20 no Top 20. S1, S2 e as referências começam no mesmo dia. As trocas ocorrem nesse dia e a cada 14 dias depois.
- **Preço e *funding*:** preço ausente no dia seguinte conta retorno 0. O *funding* foi coletado para os dias em que cada moeda podia estar na M1/M2 (até 3 dias depois de sair do Top 10/20, unindo lacunas de até 7 dias). Uma moeda segurada por até 14 dias pode ficar em dias sem *funding* coletado. Esses dias contam *funding* 0 e são contados e reportados como posição-dia. Nada é baixado para completar.
- **Custos:** base de 19,5 bps por lado (39 bps ida e volta), pessimista de 54,5 bps por lado (109 bps) e maker de 5 bps por lado (10 bps).
- **Referências, no mesmo início:** comprar e segurar BTC e cesta igual point-in-time do Top 10 (refeita a cada 3 dias, como antes).

## Medidas
Para S1 e S2, nos três custos: CAGR, retorno total, Sharpe (√365), maior queda, giro total, retorno por ano (2023 parcial, 2024, 2025 e 2026 até 21/12), contribuição das pontas comprada e vendida (com *funding*, antes dos custos), maior moeda e sua fatia do ganho, e posição-dias sem *funding*.

## Critério pré-registrado
"Anos positivos" conta 2023 (parcial), 2024, 2025 e 2026. A contagem de anos e a fatia da maior moeda usam o mesmo cenário de custo da rota testada.
- **S1 PASSAR:** pelo menos uma das rotas abaixo, com retorno positivo em **pelo menos 3 dos 4 anos** e **nenhuma moeda acima de 50%** do ganho, no mesmo cenário:
  - custo base: CAGR ≥ **15% a.a.** e Sharpe ≥ **0,8**;
  - custo maker: CAGR ≥ **20% a.a.** e Sharpe ≥ **1,0**.
- **S2 CANDIDATA A SHADOW:** no custo base, CAGR ≥ **20% a.a.**, Sharpe ≥ **1,0**, positivo em **pelo menos 3 dos 4 anos** e nenhuma moeda acima de 50% do ganho. Nunca vira aprovação direta.
- **PARAR:** se S1 não passa e S2 não é candidata. Nesse caso, a frente de momentum é encerrada.
- O custo pessimista e as referências são reportados, mas não decidem.

## Limites
- **S2 não é fora da amostra:** foi desenhada depois de ver o diagnóstico do Top 20.
- *Funding* incompleto para posições mantidas depois de saírem do universo, contado como 0.
- Volume da vela é só o da Hyperliquid. Fechamento diário, sem *stops* nem caminho intradiário. Execução maker não demonstrada.

## Próximos passos
1. Commitar este plano, depois o script e os testes, e só então rodar.
2. Se S1 passar ou S2 for candidata, qualquer shadow exigiria autorização própria e respeitaria D-012.
