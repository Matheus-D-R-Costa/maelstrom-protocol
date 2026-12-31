---
titulo: "Teto Estrutural do Copy Trading de Perps e Contradições da v6 — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-31
decisoes: [D-057]
supersede: []
---

# Teto Estrutural do Copy Trading de Perps e Contradições da v6 — Hyperliquid

Análise estrutural do gargalo central da v6 (baixa persistência de retorno passado), duas contradições mecânicas no desenho atual, quatro hipóteses comportamentais alternativas e o checklist forense gratuito para a leitura de 21/01.

**Hub:** conecta previsibilidade, motor de pesos, séries, rotação, confluência e o plano da v6. **Hipóteses e análise crítica recebidas do Maximus em 2026-12-24, registradas a pedido do fundador. Não é decisão selada, não comprova estratégia nem altera a v5b, a v6 ou o gravador D-040 em execução até 19–21/01 ([D-057](../DECISIONS.md) revogou a trava "sem v7" de D-012 em 2026-12-31; [D-029](../DECISIONS.md)).**

## 1. O teto estatístico e econômico de copiar traders individuais de perps

Os resultados do [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) (ranking `p = 0,54`; reseleção mensal `p = 0,90`; mediana futura ~0 e média truncada a `+100%` negativa nos três cortes) apontam para três limites difíceis de superar apenas com ajustes de ranking:

1. **Relação sinal-ruído (SNR) em amostras finitas:** separar *Sharpe* real de `1,0`–`1,5` de pura sorte exige múltiplos anos em regimes distintos; em perps cripto, até uma carteira acumular 2–3 anos limpos, o regime muda, o operador troca de carteira ou o sinal satura.
2. **Seleção adversa de copiabilidade (`48.354 → 66` contas):** quem tem *alpha* mais estável (formadores de mercado, arbitragem, *basis*) é estruturalmente incopiável; o que sobra após filtrar 99,86% das contas são traders discricionários de *swing*, onde habilidade persistente é rara.
3. **Variância de amostra pequena (`N = 33`) sob cauda pesada:** se toda a esperança positiva do universo depende de poucos *outliers* (`> +100%`), uma cesta sorteada de 33 contas pode passar trimestres sem capturar nenhum enquanto paga custos de rebalanceamento nas demais.

## 2. Duas contradições mecânicas identificadas na v6

1. **Paradoxo do corte de cauda direita:** se a média futura fica negativa ao limitar ganhos individuais em `+100%`, o retorno esperado positivo mora na cauda direita extrema. O Livro A da v6 aplica `1/vol` (penalizando contas assimétricas/voláteis), teto de 20% por ativo, trava de direção de 50%, alvo de vol de 2,1%/dia e rebalanceamento a cada 5 min — arriscando reconstruir artificialmente a distribuição truncada. **Cobertura ao vivo:** o **Livro B** da v6 (pesos iguais, sem trava de direção e sem alvo de vol) já testa esse contraste ao vivo na OCI até 21/01.
2. **Armadilha do colateral volátil no *spot* (conta unificada):** metade das 66 contas da v6 mantém saldo principal no *spot*. Embora `v6_index.py` (linha 62) conte apenas *stablecoins* (`USDC`, `USDT0`, `USDE`, `USDH`) no denominador de saldo efetivo, o motor **não verifica se o trader segura ativos voláteis (`BTC`, `ETH`, `HYPE`) no *spot* contra um *short* perp**. Se houver *hedge* interno via conta unificada, o seguidor herda um *short* direcional nu — possível explicação parcial do beta `−0,29` e da queda sincronizada de `−31 p.p.` em agosto/2026.

## 3. Quatro abordagens comportamentais alternativas (hipóteses não testadas)

Sem recorrer a retorno mensal passado, rebaixamento por perda ([Séries](series-promocao-rebaixamento-hyperliquid.md)) ou pesos multiplicativos ([Motor de Pesos](motor-pesos-hyperliquid.md)):

1. ***Markout* residual por fill + geometria de payoff:** trocar $N = 12$ retornos mensais por dezenas/centenas de decisões em `userFills`, medindo excesso pós-fill (`+4h`, `+24h`, `+72h`) descontando beta do BTC, mais geometria comportamental (`tempo_vencedor / tempo_perdedor`, piramidagem em lucro vs. *averaging down*). *Risco:* autocorrelação de fills na mesma tendência e atrito *taker*.
2. **Posição líquida real (`spot + perp`) + livro *beta-neutral*:** excluir contas cujo colateral *spot* seja ativo volátil (ou somar o delta *spot*) e neutralizar explicitamente o beta ponderado ao BTC, isolando apostas relativas entre ativos. *Risco:* se o ganho vier de acertar viradas do BTC, neutralizar beta zera o sinal e dobra custo de *hedge*.
3. **Replicação assimétrica (desacoplar entrada de payoff):** usar o filtro da Camada 1 só para evitar quebras, alocar risco igual por sinal/ativo sem aparar vencedores a cada 5 min e recusar adições em prejuízo (*no-add-on-drawdown*). *Risco:* cortar cedo em perps voláteis gera *whipsaw*.
4. **Condicionamento por dispersão e convicção:** sair da exposição contínua e operar apenas deslocamentos raros de concordância entre contas descorrelacionadas e convicção acima da mediana própria, reduzindo giro em ~80%–90% (alinhado a [Confluência e Especialista por Ativo](confluencia-especialista-ativo-hyperliquid.md)). *Risco:* baixa frequência de eventos e *crowding* antes de *squeezes*.

## 4. Viabilidade de teste offline (inventário real em disco em 2026-12-24)

| Item | Testável 100% offline hoje? | O que existe em disco vs. o que falta |
|---|---|---|
| Contradição A (`1/vol` + travas vs. pesos iguais) | **Parcial hoje; completo em 21/01** | `portfolio-perp-pit.json.gz` permite comparar `1/vol` vs. peso igual em retornos mensais (sem travas intradiárias); os logs ao vivo de **Livro A vs. Livro B** na OCI respondem diretamente em 21/01. |
| Contradição B (*spot* volátil contra *short* perp) | **Não hoje** (mas foto custa 66 chamadas) | `watchlist.json` salvou só `spot_stables`, não tokens voláteis; 66 chamadas `spotClearinghouseState` (peso 2) ou a leitura em 21/01 checam isso. Simulação *beta-neutral* sai 100% offline dos logs de posições da v6 em 21/01. |
| Ideia 1 (*Markout* residual por fill + geometria) | **Não hoje** | `v6-triage/evaluated.json` salvou só métricas resumidas, não os `userFills` brutos (que a API limita aos 10.000 mais recentes/conta). Nas 66 contas da v6, o *markout* das entradas de 30 dias sai offline dos logs da OCI em 21/01. |
| Ideias 3 e 4 (Replicação assimétrica e dispersão/convicção) | **Não hoje; sim em 21/01** | `portfolio` histórico não traz posições abertas ao longo do tempo; os logs de estado de 30 dias gravados por `v5b`/`v6` na OCI permitem simular ambos a custo zero em 21/01. |

## 5. Checklist forense gratuito para a leitura de 21/01 (sem alterar a `v6` em curso)

Ao encerrar os 30 dias da v6, além da leitura oficial ([D-057](../DECISIONS.md)/[D-013](../DECISIONS.md)):
1. Separar contribuição de contas com *spot* volátil (conta unificada) vs. contas puras em *stablecoin*;
2. Comparar **Livro A** (`1/vol` + travas) vs. **Livro B** (pesos iguais sem trava de direção/vol) e contra segurar sem rebalanceamento de 5 min;
3. Medir o *markout* residual por entrada (excesso sobre beta do BTC) das 33 contas do Índice.

## 6. Refinamento “Pod Shop sintético”, Acoplamento das Caudas e bateria `T1–T4` (2026-12-24)

Em resposta à discussão sobre como curar as quebras de `−100%` do [índice de *User Vaults*](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md) (D-024) trazendo controles estilo *Millennium Pod Shop* para o espelhamento sintético da `v6`, o Maximus detalhou dois limites estruturais e uma bateria forense falseável para 21/01:

### Anatomia das quebras e *Behavioral Freeze* (`reduce-only`)
- **Imunidade por *notional* travado:** no espelhamento sintético com *notional* limitado (ex.: `≤ 1×` por *pod*), uma queda de `−10%` que liquida um trader em `10×` vira apenas `−10%` no *pod*, sem precisar de *stop* curto.
- **Anatomia A (espiral comportamental / *tilt*):** aumento de alavancagem ativa no prejuízo ($\Delta L_{\text{ativo}} = L(t) - L_{\text{passivo}}(t) > \theta_{\text{tilt}}$ com `uPnL < 0`), *averaging down* ou retirada de colateral no vermelho. **Ação candidata sem *whipsaw*:** travar o *pod* em **`reduce-only` (*Behavioral Freeze*)** — ignorar 100% das adições em prejuízo e copiar apenas reduções/saídas, preservando a mão inicial caso reverta.
- **Anatomia B (quebra passiva / *short squeeze*):** posição mantida sem adições até `liquidationPx` (compatível com D-027). Monitorável via distância normalizada em volatilidade ($Z_{\text{liq}} = \vert P_{\text{mark}} - P_{\text{liq}} \vert / (P_{\text{mark}} \cdot \sigma_{\text{pos}})$), mas com trade-off inevitável de *whipsaw* em *liquidity hunts* e oscilação de `liquidationPx` em margem cruzada.

### Teorema da Parada Opcional e Acoplamento das Caudas
- Travas de risco e neutralização de beta **remodelam a distribuição, mas não criam esperança matemática positiva** a partir de um processo com $\mathbb{E}[\Delta P] \le 0$.
- Como na Camada 1 a média futura truncada em `+100%` foi negativa nos três cortes (`−4,9%`, `−1,3%`, `−12,6%`), toda a esperança positiva vem da cauda direita (`> +100%`). Há risco concreto de **acoplamento das caudas (*Right-Tail / Left-Tail Coupling*)**: selecionar por baixa alavancagem + travas de risco + neutralização de beta pode apagar os `+200%` junto com os `−100%`, devolvendo o retorno à mediana (`~0%`) menos custos.
- Em entradas direcionais, ordens passivas **`ALO`** sofrem seleção adversa (preenchem nos perdedores e perdem rompimentos vencedores), sendo candidatas apenas a *hedge* de beta e rebalanceamentos não urgentes (ver [Execução com Identidade de Carteira e Alpha Skew](execucao-identidade-carteira-skew-hyperliquid.md)).

### Bateria forense `T1–T4` (100% offline em 21/01, `R$ 0`)

| Teste | O que mede | Critério de refutação |
|---|---|---|
| **T1 — Acoplamento das Caudas** | Separa contas por anatomia prévia de risco (baixa alavancagem e zero *averaging down* vs. alavancados/*martingale*) e mede média, mediana, `% > +100%` e `% de quebras`. *(Ressalva de dados: `portfolio-perp-pit.json.gz` só tem saldo/PnL; a anatomia real de alavancagem e *averaging down* sai dos logs de 30 d da `v5b`/`v6` em 21/01.)* | Anatomia limpa reduz quebras mas perde a cauda direita, ficando com média futura $\le 0$. |
| **T2 — Decomposição `spot + perp` e $\alpha_{\text{rel}}$** | Nos 30 d da `v6` (+ foto opcional de `spotClearinghouseState` das 66 contas), separa falsos *shorts* de *spot* volátil, beta de BTC/ETH e alfa puro de seleção relativa ($\alpha_{\text{rel}}$) já descontando custo/*funding* do *hedge*. | $\alpha_{\text{rel}} \le 0$ ou sem superar o Controle de 33 contas. |
| **T3 — Ablação *Behavioral Freeze*** | Replay nos snapshots da `v6` comparando `R0` (Livro B bruto), `R1` (`R0` + `reduce-only` em $\Delta L_{\text{ativo}}$ / *averaging down*), `R2` (`R1` + corte em $Z_{\text{liq}}$ extremo) e `R3` (Livro A atual). | `R1`/`R2` não melhora retorno líquido nem *MaxDD* sobre `R0`, ou todas fecham negativas/indistinguíveis do Controle. |
| **T4 — Seleção Adversa do `ALO`** | Replay realista exigindo cruzamento estrito do preço limite para preencher em `R1`, comparando trades preenchidos vs. não preenchidos. | Trades perdidos concentram o ganho e preenchidos ficam negativos após custos. |

Se em 21/01 a `v6` reprovar e **`T1 + T2`** confirmarem acoplamento das caudas e $\alpha_{\text{rel}} \le 0$, o desenho contínuo atual fica refutado como limite daquela formulação — restando eventual `v7` (aberta por [D-057](../DECISIONS.md)) apenas para mecanismos estruturalmente distintos, com plano pré-registrado e aprovação explícita do fundador.

## 7. Hipóteses de ajuste de giro e ruído na `v6` — e seus *trade-offs* (2026-12-24)

**Hipóteses arquiteturais em `draft` (não testadas; não alteram a `v6` em execução na OCI).** No código atual (`tools/hyperliquid/v6_index.py`), o motor rebalanceia a cada `5 min` (`REBALANCE_S = 300`), com banda de `10%` (`REBALANCE_REL = 0,10`) e piso de `US$ 50` (`0,5%` da banca), pagando `~19,5 bps`/lado (`base`) inclusive quando o desvio vem apenas de oscilação de preço (`positionValue / av`). Nos primeiros 2,1 dias na OCI, esse giro já projetava `~1,0%–1,5%/mês` de custo no `A|base` (e o dobro no `B|base`) contra `+1,55%/mês` brutos da Camada 1.

### Soluções candidatas para o giro (custo de execução)

| Ajuste candidato | O que resolve | Consequência / onde pode **reduzir rendimento** ou criar risco |
|---|---|---|
| **A1. Espaçar rebalanceamento (`5 min` → `1 h`, `4 h` ou `1×/dia`)** | Corta `50%–80%` das taxas e *slippage* (`~+0,5%` a `+1,2%/mês` economizados) e reduz cortes prematuros em vencedores. | Aumenta o atraso de saída (*tracking error*): se um trader fecha antes de uma reversão brusca, o índice devolve o ganho até o próximo ciclo; também atrasa reação a colapsos (exige gatilho de emergência separado para `reduce-only` / $Z_{\text{liq}}$). |
| **A2. Alargar banda de inércia (*deadband*: `10%` → `25%–35%` e piso `≥ 2%` da banca)** | Ignora micro-ajustes dos 33 traders, reduzindo giro desnecessário. | Gera **deriva de carteira (*drift*)**: o livro fica `20%–30%` desalinhado do alvo por dias, sub-alocando o início de trades vencedores ou carregando resíduos de posições já abandonadas. |
| **A3. Rebalancear só em mudança real de `szi` (não por variação de preço)** | Elimina o “giro fantasma” quando nenhum trader operou mas o preço oscilou `+12%`, preservando a cauda direita (Contradição A). | Permite que uma moeda vencedora cresça além do peso planejado (ex.: `15% → 30%+`), **elevando concentração e *drawdown*** em reversões; exige manter uma trava de teto máximo de emergência por ativo (válvula de segurança, não rebalanceamento contínuo). |

### Soluções candidatas para o ruído (volatilidade e poder estatístico)

| Ajuste candidato | O que resolve | Consequência / onde pode **reduzir rendimento** ou criar risco |
|---|---|---|
| **B1. Corrigir conta unificada (`spot + perp` real ou excluir *spot* volátil)** | Remove falsos *shorts* de quem faz *hedge* contra *spot* (`BTC`, `ETH`, `HYPE`), cortando choques espúrios de beta negativo. | **Excluir** contas com *spot* volátil reduz o universo elegível (menos diversificação); **somar** o delta *spot* pode importar *holdings* passivos de longo prazo do trader, injetando beta *long* indesejado no índice. |
| **B2. Neutralização central de beta ao BTC/ETH (*Center Book*)** | Reduz fortemente a volatilidade mensal e impede quedas sincronizadas (como ago/2026 `−31 p.p.`), isolando seleção relativa ($\alpha_{\text{rel}}$). | **Pode apagar o próprio lucro** se a habilidade real dos traders for acertar a direção do BTC/ETH (*market timing*), além de somar custo de execução e *funding* da perna de *hedge*. Só justificável se `T2` provar $\alpha_{\text{rel}} > 0$. |
| **B3. Ampliar o número de contas (`33` → `60–100`)** | Reduz ruído idiossincrático na proporção $1/\sqrt{N}$ e aumenta o *netting* natural entre contas, baixando o giro líquido. | **Diluição do sinal:** ampliar a cesta pode exigir relaxar filtros ou incluir contas menos ativas/mais próximas da média do mercado (`~0%`), além de dobrar o consumo de peso na API da Hyperliquid. |
| **B4. Alongar janela de validação (`30 d` → `90–180 d`)** | Único remédio real contra o ruído estatístico intrínseco de 1 mês (mesmo um motor de Sharpe `1,5` tem `~33%` de chance de fechar um mês isolado negativo, mas `~77%–85%` positivo em 3–6 meses). | **Custo de tempo e mudança de regime:** atrasa decisões em 3–6 meses, período em que o regime de mercado ou a composição dos traders pode mudar. |

### Regra de calibração e disciplina
Nenhuma combinação `A1–A3` + `B1–B4` cria retorno positivo se o sinal subjacente for nulo (Teorema da Parada Opcional, Seção 6). Todos os ajustes acima ficam condicionados à leitura oficial de 19–21/01 ([D-057](../DECISIONS.md)/[D-013](../DECISIONS.md)) e ao raio-X **`T1–T4`**, e qualquer teste futuro exigirá pré-registro em amostra nova (sem otimizar banda ou frequência sobre os mesmos 30 dias da `v6`).

## 8. Achados forenses ao vivo na `v6` (dia 3, 2026-12-25) e checklist extra para 21/01

**Observação forense ao vivo (`draft`, sem alterar a `v6` rodando na OCI).** A inspeção dos logs de 3 dias da `v6` (`A|base −1,05%` / `−US$ 105`, `C|base +0,51%`, contra BTC `+4,88%` no período de referência) somada a 8 consultas públicas gratuitas locais (`spotClearinghouseState` e `clearinghouseState`) autorizadas pelo fundador em 2026-12-25 trouxe quatro constatações concretas:

1. **Sequestro por alavancagem (`MAX_TRADER_LEVERAGE = 3,0×`) confirmado ao vivo:** dos 9 traders do Índice posicionados em BTC, **6 estavam comprados** (`+5,17%` somados), mas apenas **2 contas (`0x169282af…` e `0x56f804f3…`)** bateram no teto `−3,0×`, empurrando `−17,92%` e invertendo o Índice inteiro para `−12,75%` *short* em BTC (`−US$ 45,74` no `A|base`; `−US$ 76,41` no `B|base`).
2. **Não era *hedge* de *spot* na Hyperliquid — era alavancagem extrema (`6×–20×`) e entrada tardia em *short* antigo:**
   - **`0x169282af…`:** `0` BTC no spot (apenas `US$ 194,5 mil` em `USDC`); **`SHORT 57,43 BTC` (`US$ 2,84 mi`) em isolada `20×`** (`~14,6×` sobre o `USDC` total), `entryPx US$ 49.550,4`, `uPnl +US$ 6,1 mil`, `liquidationPx US$ 51.328,2` (a `+3,8%`).
   - **`0x56f804f3…`:** `0` BTC no spot (apenas `US$ 197,1 mil` em `USDC`); **`SHORT 25,02 BTC` (`US$ 1,24 mi`) em `cross 25×`** (`~6,3×` sobre o `USDC` total), `entryPx US$ 46.461,5`, **`uPnl −US$ 74,9 mil`**, `liquidationPx US$ 56.625,8`.
   - **`0xc68eed4e…` (maior *short* de ZEC):** `0` ZEC no spot (`US$ 415,0 mil` em `USDC` + `US$ 18,4 mil` em `MAX`); **`SHORT 1.040 ZEC` (`US$ 829 mil`, `cross 10×`)** aberto lá em `US$ 952,79` com **`uPnl +US$ 161,5 mil`** de lucro acumulado. O trader estava folgado no ganho; a `v6` ligou em 22/12 no meio do repique e tomou `−US$ 30,43` (`A|base`). *(Ressalva: não é possível descartar *spot* mantido fora da Hyperliquid, mas on-chain na Hyperliquid há zero BTC/ZEC spot nessas 3 contas.)*
3. **Bug real de dupla contagem em conta unificada confirmado em 39/66 contas (73% do Índice!):** uma varredura local das 66 contas em 2026-12-25 (`134` consultas, `0` erros `429`) mostrou que em **24/33 contas do Índice** e **15/33 do Controle**, `spot.USDC.hold` coincide com a margem bloqueada dos perps — já contida em `spot.USDC.total` e também reportada em `perp.marginSummary.accountValue` (ex.: `0x169282af…` com `hold = US$ 145.045,55 = perp.accountValue` dentro de `total = US$ 194.501,74`; `0x220d1552…` `32.204`; `0x4ee9acba…` `1.098`; `0x27c5fdef…` `176.334`). Somar `accountValue + spot_stables` (`v6_index.py:125`) infla o saldo em até `2×`, **encolhendo pela metade o peso efetivo dos traders conservadores** enquanto contas em `15×–25×` seguem batendo no teto de `3,0×`. Além disso, a varredura provou que **0/66 contas** mantinham *hedge* relevante de `UBTC`/`UETH`/`HYPE`/`ZEC` no spot da Hyperliquid na data — o viés ativo hoje vem da dupla contagem de `USDC.hold` + teto de `3×`, não de *spot* volátil.
4. **Podagem no *warmup* e giro concentrado:** `50%` de *warmup* + piso de `US$ 50` restringiram `A|base` a 7 moedas em 3 dias (deixando de fora *longs* lucrativos como `LIT`, `ENA` e `EIGEN`, que entraram em `B|base`), e `62%` dos trades (`33/53`) ocorreram apenas em `BTC` (`16`) e `ZEC` (`17`).

### Auditoria linha por linha de `v6_index.py` — 7 bugs técnicos identificados (2026-12-25)

Registro destinado ao desenvolvedor da `v6` para correção futura ou ponderação na leitura de 21/01 (a contabilidade central de `Book.trade()`, `Book.equity()` e `Book.pay_funding()` está **correta**; os 7 itens abaixo são defeitos de leitura, controle e auditoria):

| # | Gravidade | Onde (`v6_index.py`) | Bug comprovado |
|---|---|---|---|
| **1** | **Grave** | `trader_exposures` (`L125`) e `live_balance_filter` (`L521`) | **Dupla contagem de `USDC.hold` em conta unificada:** afeta **24/33 do Índice (`73%`) e 15/33 do Controle (`45%`)**, inflando o denominador em até `2×` e reduzindo o peso relativo de contas conservadoras frente às hiper-alavancadas. |
| **2** | **Grave** | `trader_exposures` (`L125–L127`) e `spot_stables` (`L141–L145`) | **Empréstimo negativo no spot zera conta ativa:** no Controle, `0xc201f6eb…` (`perp +US$ 12k`, `spot_stables −US$ 129,8k`, `SHORT BTC US$ 120k`) foi zerado por `av < US$ 10k`. Além disso, contas que sacam abaixo de `US$ 10k` (`2/33` Índice, `2/33` Controle) viram peso morto sem redistribuição. |
| **3** | **Grave** | `rebalance_orders` (`L188–L194`) | **Posições “zumbi” `≤ US$ 50`:** quando todos os traders fecham um ativo (`target_usd == 0`), qualquer resíduo `≤ US$ 50` falha em `abs(diff) > REBALANCE_MIN_USD` e **nunca é encerrado** (ex.: `ETH` em `C|base` hoje com `−US$ 16,02`). Correção: sempre zerar quando `target == 0`. |
| **4** | **Médio** | `poll_spot`/`poll_states` (`L340–L358`) e `main` (`L590–L598`) | **Sem parada imediata em `HTTP 429`/`502`:** o backoff só roda após `step()` terminar todas as `66–132` chamadas. Em 24/12, disparou `99` erros `HTTP 502` seguidos; um `429` no trader #1 martelaria mais `131` chamadas, arriscando derrubar a `v5b` no mesmo IP. |
| **5** | **Médio** | `step` (`L360–L398`) e `IndexVol.step` (`L207–L215`) | **Derrapagem de ciclo e *funding*:** nos logs da OCI, o ciclo real roda a cada **`365 s` (`6m05s`, `p95 = 7m00s`)** em vez de `300 s`; o *funding* escorrega da hora cheia UTC e perde horas em quedas (`70` cobranças em `71,8 h` após o reboot da VM em `23/12 17:30–18:14 UTC`); no `IndexVol`, o Dia 1 parcial (`7,5 h`) entra como dia cheio e a exposição pulará de `50%` para `100%` de uma vez no Dia 14 (~05/01). |
| **6** | **Baixo** | `trader_exposures` (`L130`) | **Sem filtro de HIP-3 (`:`) ou `#` ao vivo:** se uma conta congelada abrir um HIP-3 depois, o ativo entra no `gross` e distorce a normalização `3×` (`0` ocorrências até 25/12). |
| **7** | **Baixo** | `step`/`main`/`summarize` | **Auditoria e sinal:** `events-*.jsonl` não grava `exposures` por trader (`state.json` sobrescreve), `main()` só captura `SIGINT` (não `SIGTERM` do `systemd`), e `funding` no `summary` usa sinal de `paid` (`−0,40` significa receita de `+US$ 0,40`). |

**Separação metodológica (não misturar bugfix técnico com mudança de estratégia):** os itens **#1–#7** são defeitos técnicos de implementação; já `C1–C3` abaixo e `A1–A3`/`B1–B4` são **mudanças de estratégia** e nunca devem ser aplicadas no meio de um experimento em andamento.

### Revisão independente dos 7 itens (2026-12-28)

Onde diverge da tabela acima, **vale esta revisão**. Base: modo oficial de cada conta (`userAbstraction`), dois retratos das 66 contas com cerca de 5 minutos entre eles, logs da OCI copiados só para leitura e recálculo com as próprias funções de `v6_index.py`. [Saldos por conta](../raw/processed/2026-12-28-v6-saldo-unificado/accounts.json).

**A dupla contagem é real e mais ampla.** São contas unificadas ou de *portfolio margin* **33/33 no Índice e 29/33 no Controle**. A [documentação](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/account-abstraction-modes) diz que nesses modos os saldos ficam no *spot* e o estado dos perps não é significativo. Nos retratos, o `total` do *spot* andou junto com o lucro aberto dos perps, ou seja, já o inclui. Comparar `hold` com `accountValue` só achava parte dos casos.

**O efeito na carteira é bem menor que "metade do peso":**

| Alvo recalculado em 28/12 | Bruto, hoje → corrigido | Semelhança de direção (1 = igual) | Moedas que trocam de lado |
|---|---|---|---|
| Índice (A) | 21,2% → 26,1% | 0,998 | 0 |
| Índice, pesos iguais (B) | 21,8% → 26,6% | 0,999 | 0 |
| Controle (C) | 21,2% → 21,5% | 0,976 | 0 |

- Nas 22 contas do Índice com posição, o saldo está inflado em **1,15× na mediana**. As duas únicas perto de 2× (`0x169282af…` e `0x56f804f3…`) batem no teto de 3× com ou sem a correção.
- Corrigir aumentaria a aposta do Índice em ~23% **na mesma direção**. Não teria evitado a perda; provavelmente a aumentaria.
- **A lista congelada não muda:** no congelamento, toda conta unificada escolhida tinha US$ 10 mil ou mais só no *spot*.
- É um retrato de um dia. Não dá para refazer os seis dias anteriores com exatidão, porque a v6 não guarda a exposição de cada trader.

| # | Conferência |
|---|---|
| **1** | **Confirmado; gravidade média.** O plano já listava como "limite conhecido", mas supunha poucas contas. |
| **2** | **Não é bug.** Zerar saldo negativo e não redistribuir são regras do plano. `0xc201f6eb…` está vendida em 7,93 BTC nos perps e tem 8,40 BTC no *spot*: é *hedge*, e incluí-la copiaria uma aposta de queda que não existe. O "`0/66` *hedges*" de 25/12 não vale para 28/12. |
| **3** | **Efeito real, mas é a regra escrita no plano.** Hoje não há nenhuma posição zumbi nos três livros base; cada uma ficaria limitada a US$ 50. |
| **4** | **Confirmado; risco baixo.** O laço continua depois de um 429, mas o cliente limita a v6 a ~300 de peso por minuto. Com ~220 da v5b, fica longe de 1.200. Nenhum 429 em seis dias. |
| **5** | **Medições confirmadas; efeito pequeno.** Ciclo mediano de 365 s e 137 cobranças de *funding* em 139,5 h; o *funding* acumulado é de US$ 0,66 no A. O salto de 50% para 100% está no plano. |
| **6** | **Não se confirma.** A consulta usada só devolve os perps da DEX principal; nenhuma moeda com `:` ou `#` apareceu nas 66 contas. |
| **7** | **Confirmado na falta de exposições por trader**, a lacuna que mais atrapalha a autópsia. O `SIGTERM` perde no máximo um ciclo, porque o estado é salvo a cada volta. O sinal do *funding* é convenção. |

**Reiniciar agora teria um custo de rigor:** o A está em −1,19% e o B em −2,15%. Descartar esses dias depois de vê-los daria à v6 uma segunda chance que a regra de D-012 não previa.

### Correções estruturais candidatas adicionais (somente pós-21/01)

| Ajuste candidato | O que ataca | *Trade-off* / risco |
|---|---|---|
| **C1. Baixar `MAX_TRADER_LEVERAGE` (`3,0×` → `1,0×`) ou votar por direção normalizada** | Impede que 2 contas em `6×–20×` sequestrem o consenso de 6 contas conservadoras; em 2026-12-25 teria neutralizado quase toda a perda em BTC (`~−US$ 45` no `A|base`), reduzindo a queda total de `−1,05%` para `~−0,5%` (ainda negativa por `PUMP`/`ZEC`/`VVV`). | Reduz exposição quando uma conta alavancada acerta a tendência (acoplamento das caudas, Seção 6). |
| **C2. Corrigir dupla contagem de conta unificada (`hold` vs. `accountValue`) + ler *spot* volátil** | Mede a alavancagem real do trader sem inflar o denominador em até `2×` e detecta *hedges* contra *spot* na Hyperliquid. | Exige validar exatamente a semântica de `hold`/`accountValue` em contas unificadas vs. clássicas antes de alterar o cálculo. |
| **C3. Consenso mínimo por ativo e cuidado com posições herdadas** | Evita abrir posição contra a maioria ou copiar no fim do movimento um *short* antigo já com grande `uPnl` acumulado (como `ZEC` em `0xc68eed4e…`). | Pode perder tendências prolongadas iniciadas antes da entrada do motor ou reduzir a diversificação efetiva. |

### Checklist obrigatório para a autópsia de 21/01 (somado a `T1–T4`)
- **Desempenho trader por trader independente da `v6`:** consultar `portfolio` (`perpMonth`) das 66 contas (33 Índice + 33 Controle) e comparar contra `A|base`, `B|base` e `C|base` para isolar se eventual falha veio dos traders ou da engenharia da `v6`.
- **Auditoria de `spotClearinghouseState` das 66 contas:** separar *spot* volátil de dupla contagem de `USDC.hold` e mapear quantas contas do Índice operam com alavancagem real `> 5×`.
- **Limitação técnica dos logs da `v6`:** `V6Shadow.step()` grava em `events-*.jsonl` apenas eventos agregados por livro (`trade`, `funding`, `mark`), sobrescrevendo `exposures` em `state.json` a cada ciclo. Um *replay* exato por trader (`T3`) exigirá reconstrução via `userFillsByTime` em 21/01 (com autorização do fundador).

**Nota contextual sobre a conclusão do Maximus:** na mesma troca, o Maximus voltou a sugerir V1 (opções binárias Polymarket × HL), V3 (LP concentrado + *hedge*) e HLP (+17,2% a.a., queda < 1%) como planos B. Esses pontos já haviam sido atualizados/refutados na análise paralela de 2026-12-24: spread cripto na Polymarket já em `1,0¢` contra `1,05¢/min` no BTC (V1), concentração `21×` multiplicando taxas e LVR igualmente (V3), HLP com `+10%` nos últimos 12 meses e queda de `−5,9%` em 2023, e V4 encerrado na porta de entrada por amostra insuficiente (`22` *cliffs* contra `200` exigidos, [D-029](../DECISIONS.md)).

## Fonte

- Resposta técnica do Maximus em 2026-12-24 sobre o problema central da v6 (em continuidade à análise de vetores [resposta-maximus-vetores-2026-12-24.md](../raw/processed/resposta-maximus-vetores-2026-12-24.md)), verificada contra `tools/hyperliquid/v6_index.py` e o cache local em 2026-12-24.
- Segunda resposta técnica do Maximus em 2026-12-24 sobre a hipótese “Pod Shop sintético” (*Behavioral Freeze* `reduce-only`, Acoplamento das Caudas e bateria forense `T1–T4`), com ressalva de cobertura de dados do cache `portfolio-perp-pit.json.gz`.
- Discussão de 2026-12-24 sobre os parâmetros reais de giro em `tools/hyperliquid/v6_index.py` (`REBALANCE_S = 300`, `REBALANCE_REL = 0,10`, `REBALANCE_MIN_USD = 50`) e trade-offs de redução de giro e ruído (`A1–A3`, `B1–B4`).
- Auditoria forense ao vivo da `v6` na OCI em 2026-12-25 (dia 3) + varredura local de `spotClearinghouseState` e `clearinghouseState` das **66 contas** (`134` consultas gratuitas, `0` erros `429`) e revisão linha por linha de `tools/hyperliquid/v6_index.py` autorizadas pelo fundador.

## Páginas relacionadas

- [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid](confluencia-especialista-ativo-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Execução com Identidade de Carteira e Alpha Skew — Hyperliquid](execucao-identidade-carteira-skew-hyperliquid.md)
