# Gate v5b — persistência da seleção por consistência (Hyperliquid)

**Status:** executado em 2026-12-21 com aprovação do fundador (piloto e fase 2): 1.970 chamadas, todas HTTP 200. **Veredito: INCONCLUSIVO** — diferença agregada +0,29 p.p./mês, p = 0,54, 2 de 3 cortes positivos. Ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) e [piloto](../raw/processed/2026-12-21-hyperliquid-gate-v5b-pilot-report.md). Triagem exploratória gratuita dentro de D-009; não reabre D-007, não libera capital, ordens ou bot e não altera a v4, a v5b, suas watchlists ou a OCI. Um resultado PASSAR não promete rentabilidade.

Motivação: [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](../wiki/sorte-ruido-selecao-hyperliquid.md).

## Pergunta
A regra de consistência da v5b, aplicada **só com dados disponíveis até uma data de corte**, separa contas que continuam lucrando em perpétuos nos meses seguintes melhor do que as contas que ela reprova?

Não responde se um seguidor lucraria após latência e custos; isso continua com os *shadows*.

## Universo
- As **1.970** contas de `portfolio_screened` em [candidates.json da v5b](../raw/processed/2026-12-20-hyperliquid-shadow-select-v5b/candidates.json).
- **Viés conhecido e não corrigível aqui:** o pré-filtro usou dados de 2026-12 (leaderboard atual, `accountValue`, giro e `allTime` PnL ≥ US$ 50 mil), que incluem os meses de teste; contas que quebraram e saíram do leaderboard não estão no universo. Por isso o teste principal é **relativo** (aprovados contra reprovados dentro do mesmo universo); resultados absolutos ficam inflados.

## Dados
- Uma chamada `portfolio` por conta; usar apenas `perpAllTime` (`pnlHistory` e `accountValueHistory`).
- Respostas brutas salvas compactadas em `raw/processed/<data>-hyperliquid-gate-v5b/`, para reprocessar offline sem nova coleta.

## Datas de corte e janelas futuras (pré-registradas)
| Corte | Seleção usa meses completos até | Janela futura avaliada |
|---|---|---|
| T1 | 2026-02-28 | mar–mai 2026 |
| T2 | 2026-05-31 | jun–ago 2026 |
| T3 | 2026-08-31 | set–nov 2026 |

Janelas futuras sem sobreposição; dezembro de 2026 (incompleto) fica fora.

## Regra aplicada em cada corte
- Truncar os pontos de `perpAllTime` em ≤ fim do mês de corte e chamar `monthly_returns` e `consistency` de `tools/hyperliquid/shadow_select.py` **sem alterar nenhum limiar** (≥ 12 meses completos, saldo médio mensal ≥ US$ 10 mil, ≥ 60% de meses positivos, mediana > 0, PnL de 12 meses > 0, melhor mês ≤ 50%).
- Filtros de copiabilidade (fills de 30 dias, posições abertas, sobreposição *long/short*) **não** são reproduzíveis no passado e ficam fora; o teste avalia só a consistência.

## Grupos por corte
- **A — aprovados** pela regra no corte.
- **B — reprovados elegíveis:** contas com ≥ 12 meses completos no corte que falharam em algum critério.
- **C — top 10** de A por `consistency_score`.
- **D — 10 sorteados** de A (semente fixa `20261221`), para comparar ranking contra sorte.

## Métricas na janela futura (por conta)
- **Principal:** retorno mensal mediano em perps (PnL do mês / saldo perp médio do mês, mesma conta de `monthly_returns`).
- Secundárias: PnL somado em US$, fração de meses positivos, correlação de Spearman entre escore no corte e retorno futuro dentro de A.

## Critérios de decisão (pré-registrados)
- Diferença principal: mediana do grupo A menos mediana do grupo B, por corte e agregada; incerteza por teste de permutação dos rótulos A/B (10.000 permutações, semente fixa).
- **PASSAR:** diferença agregada > 0 com p < 0,05 **e** diferença > 0 em pelo menos 2 dos 3 cortes.
- **PARAR:** diferença agregada ≤ 0 **ou** diferença ≤ 0 em pelo menos 2 dos 3 cortes.
- **INCONCLUSIVO:** demais casos, ou menos de 30 contas em A num corte (esse corte conta como ausente; com menos de 2 cortes válidos, o veredito é INCONCLUSIVO).
- C contra A e C contra D são diagnósticos do ranking, não critérios de aprovação. PARAR encerra esta rota de validação da seleção, não prova que nenhum trader tenha habilidade.

## Orçamento de API (proposta)
- Fonte: `POST https://api.hyperliquid.xyz/info`, tipo `portfolio`. A documentação não lista `portfolio` pelo nome; assumir o peso padrão de 20 e **reservar 30 por chamada** como hipótese conservadora.
- **Fase 1 — piloto:** 100 contas sorteadas (semente fixa); 100 chamadas, 3.000 de peso reservado, ≈ 5 min. Se a extrapolação indicar menos de 30 aprovados em todos os cortes, parar com INCONCLUSIVO sem a fase 2.
- **Fase 2 — restante:** 1.870 chamadas, ≈ 56.100 de peso reservado, ≈ 94 min.
- Ritmo: reservar o peso **antes** de cada chamada; janela móvel de 60 s com no máximo 600 de peso (metade do limite por IP); recusar a chamada que faria a reserva total passar do teto da fase; sem retry automático.
- Parada: qualquer HTTP diferente de 200, erro no corpo, `perpAllTime` ausente de forma sistemática ou peso acima do teto. Respostas já salvas permitem retomar sem repetir chamadas.
- Execução nesta máquina local, cujo IPv4 de saída foi verificado como diferente do da OCI em 2026-12-21; reconferir antes de executar. Nunca usar o IP da OCI.

## Código e testes (proposta, não criados)
- `tools/hyperliquid/gate_v5b.py`, reaproveitando `monthly_returns` e `consistency` de `shadow_select.py`, com coleta, cache e análise separados.
- `tools/hyperliquid/test_gate_v5b.py`: nenhum ponto posterior ao corte entra na seleção; meses futuros calculados corretamente; contas sem `perpAllTime` classificadas como ausentes, não como zero.
- Relatório em `raw/processed/<data>-hyperliquid-gate-v5b-report.md`, com contagens por corte, distribuição das métricas, chamadas, peso e limitações.

## Extensão — camada 1 (registrada em 2026-12-21, antes da coleta)
Autorizada pelo fundador após o veredito da consistência. Pergunta: o pré-filtro de PnL (contas com PnL acumulado ≥ US$ 50 mil) separa contas que continuam lucrando em perps melhor que as demais contas de tamanho e atividade parecidos?
- **Universo:** `stage1_size_active` recalculado a partir do leaderboard público baixado em 2026-12-21 (US$ 25 mil–5 mi de saldo, volume de 30 dias ≥ US$ 25 mil, giro 0,5–30×), com as mesmas funções de `shadow_select.py`. É um dia depois do congelamento da v5b; diferenças de saldo de um dia mudam algumas contas de faixa.
- **Dados:** `perpAllTime` de todas as contas do universo, reaproveitando o cache das 1.970 já consultadas.
- **Elegível no corte:** pelo menos 3 meses completos válidos até o corte (mesma convenção de `monthly_returns`).
- **Grupo P:** PnL perp acumulado no fim do mês de corte ≥ US$ 50 mil (versão sem olhar o futuro do filtro). **Grupo N:** os demais elegíveis.
- **Métrica, cortes, permutação e critérios PASSAR / PARAR / INCONCLUSIVO:** idênticos aos da consistência, com P no lugar de A e N no lugar de B.
- **Diagnóstico, não critério:** o mesmo teste com o filtro de hoje (`allTime` ≥ US$ 50 mil no leaderboard de 2026-12-21), que olha o futuro e só mostra o tamanho da contaminação.
- **Orçamento:** 1 download do leaderboard e uma consulta `portfolio` por conta ainda fora do cache (estimativa ≈ 2.900), no mesmo ritmo (≤ 600 de peso por minuto, reserva antes de cada chamada, parada no primeiro erro).

## Extensão — reseleção mensal (registrada em 2026-12-21, antes de rodar)
Autorizada pelo fundador. Pergunta: se a regra de consistência for reaplicada todo mês, os aprovados vão melhor que os reprovados **no mês seguinte**? Testa se o edge, se existir, dura menos que a janela de 3 meses do teste principal.
- **Universo e regra:** as mesmas 1.970 contas e a mesma `consistency`, sem filtros de copiabilidade; sem nenhuma consulta nova (só o cache já baixado).
- **Cortes:** fim de cada mês de 2026-01 a 2026-10; **janela futura: só o mês seguinte** (fev a nov/2026).
- **Métrica:** retorno mensal perp do mês seguinte de cada conta (mesma convenção de `monthly_returns`, contas sem mês válido ficam fora).
- **Corte válido:** ≥ 30 contas com mês futuro em A e em B. Menos de 5 cortes válidos → INCONCLUSIVO.
- **Veredito:** mesmo teste de permutação dentro de cada corte. PASSAR se a diferença agregada for > 0, p < 0,05 e positiva na maioria dos cortes válidos; PARAR se a agregada for ≤ 0 ou negativa na maioria; INCONCLUSIVO nos demais casos.
- **Diagnóstico:** Spearman entre escore e mês seguinte dentro de A, por corte.
- **Limitação própria:** os meses futuros de mar a nov/2026 já foram vistos de forma agregada no teste principal; o teste não é independente dele. Cortes consecutivos compartilham contas e meses de seleção, então não são amostras independentes.

## Extensão — mercado ou habilidade (registrada em 2026-12-21, antes de rodar)
Autorizada pelo fundador. Pergunta: quanto do retorno mensal das contas é só acompanhar o mercado (BTC) e quanto sobra além disso? Diagnóstico, sem veredito PASSAR/PARAR.
- **Dados:** 1 consulta `candleSnapshot` do BTC perp, velas diárias desde 2024-01-01, desta máquina; fechamento do último dia de cada mês. Retorno mensal do BTC = variação entre fechamentos de fim de mês.
- **Contas:** as 1.970 do Gate, com retornos mensais perp pela convenção de `monthly_returns` até nov/2026; só contas com ≥ 12 meses válidos.
- **Modelo por conta:** regressão `retorno da conta = alfa + beta × retorno do BTC`. Alfa é o que sobra por mês além do mercado.
- **Grupos:** aprovadas na regra de consistência no fim de nov/2026, as demais elegíveis e o Principal da v5b.
- **Medidas:** mediana de beta, de alfa e de R² por grupo; fração de contas com alfa positivo e estatística t > 2, comparada aos ~2,5% esperados por acaso; correlação, mês a mês, entre a mediana das aprovadas e o BTC; retorno do BTC em ago/2026.
- **Limitações:** só BTC como mercado (HYPE e outras altcoins ficam no alfa); contas mudam de direção ao longo do tempo, então um beta fixo é aproximação; o universo de sobreviventes infla o alfa; t > 2 com 12–24 meses é pouco poder estatístico.

## Extensão — universo "como era na data" (registrada em 2026-12-21, antes da coleta)
**Resultado (2026-12-21):** camada 1 **INCONCLUSIVO** (+3,7 p.p. em 3 meses, p = 0,060, 2 de 3 cortes); consistência INCONCLUSIVO (aprovados < 30 por corte). Ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).
Autorizada pelo fundador, com coleta a partir da OCI e permissão para parar a v4 para liberar orçamento de IP; a v5b não pode ser tocada. Motivo: o leaderboard guarda as contas que quebraram ([diagnóstico](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)), e o viés de sobrevivência dos testes anteriores veio do filtro de saldo **atual**.
- **Fonte:** leaderboard completo salvo em 2026-12-21 (48.354 linhas).
- **Amostra:** 5.000 endereços sorteados uniformemente, com semente `20261221`. Contas já no cache não são consultadas de novo.
- **Dados:** `perpAllTime` de cada conta (uma consulta `portfolio`), em cache próprio (`portfolio-perp-pit.json.gz`).
- **Elegível no corte (sem olhar o futuro):** saldo perp médio no mês de corte entre US$ 25 mil e US$ 5 mi, a mesma faixa da v5b, e ≥ 3 meses completos válidos até o corte. O filtro de giro mensal da v5b não é reproduzível com o histórico disponível e fica de fora.
- **Métrica principal:** variação do PnL perp acumulado do fim do corte ao fim da janela de 3 meses, dividida pelo saldo médio do mês de corte (`forward_change`), com perda limitada a −100%. Uma conta que quebrou conta como perda, em vez de sumir. Secundária: a métrica anterior (mediana mensal de `monthly_returns`).
- **Cortes:** os mesmos três (2026-02, 2026-05, 2026-08), com janelas de 3 meses.
- **Testes com os mesmos critérios de veredito do teste principal** (mínimo de 30 por grupo, permutação dentro dos cortes, maioria dos cortes):
  1. **Consistência:** aprovados na regra da v5b × demais elegíveis com ≥ 12 meses.
  2. **Camada 1:** PnL perp acumulado no corte ≥ US$ 50 mil × demais elegíveis.
- **Descritivo, sem veredito:**
  - Por corte, fração das elegíveis que estavam "mortas" no fim de nov/2026 (saldo < US$ 1 mil).
  - Mediana e média da métrica principal de todas as elegíveis, com intervalo *bootstrap* de 95%. É a estimativa do resultado de copiar um trader elegível qualquer, antes de custos.
- **Execução:**
  - Coleta na OCI, num diretório separado dos *shadows*, com ≤ 600 de peso por minuto e parada no primeiro erro.
  - Antes de começar, a v4 é parada com backup dos dados e do journal; a v5b não é tocada.
  - O cache volta para esta máquina para a análise.
- **Limitações:** contas removidas do leaderboard, se isso existir, continuam invisíveis; o saldo perp ignora saldo em spot e subcontas; a amostra é de 10% do leaderboard; os meses já foram vistos nos testes anteriores.

## Limitações declaradas
- Universo com viés de sobrevivência e pré-filtro que olha o futuro (ver Universo).
- Só a parte de consistência da seleção é testada.
- Três cortes em 2026 cobrem um único ano de regime de mercado.
- Resolução de `pnlHistory` define a precisão das fronteiras mensais; usa-se a mesma convenção da v5b.
